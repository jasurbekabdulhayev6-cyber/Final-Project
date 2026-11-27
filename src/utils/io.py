"""
I/O Utilities for Data Processing and Checkpointing
"""
from __future__ import annotations

import os
import json
import pandas as pd
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import yaml


def read_parquet_safe(path: Union[str, Path], **kwargs) -> Optional[pd.DataFrame]:
    """
    Safely read a parquet file, returning None if not found.

    Args:
        path: Path to parquet file
        **kwargs: Additional arguments to pd.read_parquet

    Returns:
        DataFrame or None if file doesn't exist
    """
    path = Path(path)
    if not path.exists():
        return None
    try:
        return pd.read_parquet(path, **kwargs)
    except Exception as e:
        print(f"Error reading {path}: {e}")
        return None


def write_parquet_safe(df: pd.DataFrame, path: Union[str, Path], **kwargs) -> bool:
    """
    Safely write a DataFrame to parquet, creating directories if needed.

    Args:
        df: DataFrame to write
        path: Output path
        **kwargs: Additional arguments to df.to_parquet

    Returns:
        True if successful
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        df.to_parquet(path, **kwargs)
        return True
    except Exception as e:
        print(f"Error writing {path}: {e}")
        return False


def load_config(config_path: Union[str, Path]) -> Dict[str, Any]:
    """
    Load configuration from YAML file.

    Args:
        config_path: Path to config.yaml

    Returns:
        Configuration dictionary
    """
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def save_checkpoint(
    data: Any,
    checkpoint_dir: Union[str, Path],
    name: str,
    metadata: Optional[Dict[str, Any]] = None,
) -> Path:
    """
    Save a checkpoint with metadata.

    Args:
        data: Data to checkpoint (DataFrame, dict, or list)
        checkpoint_dir: Directory for checkpoints
        name: Checkpoint name (without extension)
        metadata: Optional metadata dict

    Returns:
        Path to saved checkpoint
    """
    checkpoint_dir = Path(checkpoint_dir)
    checkpoint_dir.mkdir(parents=True, exist_ok=True)

    # Save data
    if isinstance(data, pd.DataFrame):
        data_path = checkpoint_dir / f"{name}.parquet"
        data.to_parquet(data_path, index=False)
    elif isinstance(data, (dict, list)):
        data_path = checkpoint_dir / f"{name}.json"
        with open(data_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, default=str, ensure_ascii=False, indent=2)
    else:
        raise ValueError(f"Unsupported data type for checkpoint: {type(data)}")

    # Save metadata
    meta = {
        'name': name,
        'type': type(data).__name__,
        'timestamp': pd.Timestamp.now().isoformat(),
        'rows': len(data) if hasattr(data, '__len__') else None,
        'columns': list(data.columns) if isinstance(data, pd.DataFrame) else None,
    }
    if metadata:
        meta.update(metadata)

    meta_path = checkpoint_dir / f"{name}_meta.json"
    with open(meta_path, 'w', encoding='utf-8') as f:
        json.dump(meta, f, default=str, ensure_ascii=False, indent=2)

    return data_path


def load_checkpoint(
    checkpoint_dir: Union[str, Path],
    name: str,
    as_dataframe: bool = True,
) -> Optional[Any]:
    """
    Load a checkpoint.

    Args:
        checkpoint_dir: Directory containing checkpoints
        name: Checkpoint name (without extension)
        as_dataframe: If True, try to load as DataFrame first

    Returns:
        Loaded data or None if not found
    """
    checkpoint_dir = Path(checkpoint_dir)

    # Try parquet first (for DataFrames)
    if as_dataframe:
        parquet_path = checkpoint_dir / f"{name}.parquet"
        if parquet_path.exists():
            return pd.read_parquet(parquet_path)

    # Try JSON
    json_path = checkpoint_dir / f"{name}.json"
    if json_path.exists():
        with open(json_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    return None


def list_checkpoints(checkpoint_dir: Union[str, Path]) -> List[Dict[str, Any]]:
    """
    List all available checkpoints with metadata.

    Args:
        checkpoint_dir: Directory containing checkpoints

    Returns:
        List of checkpoint metadata dicts
    """
    checkpoint_dir = Path(checkpoint_dir)
    if not checkpoint_dir.exists():
        return []

    checkpoints = []
    for meta_file in checkpoint_dir.glob("*_meta.json"):
        try:
            with open(meta_file, 'r', encoding='utf-8') as f:
                meta = json.load(f)
            checkpoints.append(meta)
        except Exception as e:
            print(f"Error reading {meta_file}: {e}")

    # Sort by timestamp
    checkpoints.sort(key=lambda x: x.get('timestamp', ''))
    return checkpoints


def get_latest_checkpoint(checkpoint_dir: Union[str, Path], prefix: str = "") -> Optional[Path]:
    """
    Get the path to the latest checkpoint matching a prefix.

    Args:
        checkpoint_dir: Directory containing checkpoints
        prefix: Optional prefix to filter by

    Returns:
        Path to latest checkpoint data file, or None
    """
    checkpoints = list_checkpoints(checkpoint_dir)
    if not checkpoints:
        return None

    if prefix:
        checkpoints = [c for c in checkpoints if c.get('name', '').startswith(prefix)]

    if not checkpoints:
        return None

    latest = checkpoints[-1]
    name = latest['name']

    # Prefer parquet
    parquet_path = Path(checkpoint_dir) / f"{name}.parquet"
    if parquet_path.exists():
        return parquet_path

    json_path = Path(checkpoint_dir) / f"{name}.json"
    if json_path.exists():
        return json_path

    return None


def save_stage_output(
    df: pd.DataFrame,
    output_dir: Union[str, Path],
    stage_name: str,
    partition_cols: Optional[List[str]] = None,
) -> Path:
    """
    Save a processing stage output with partitioning.

    Args:
        df: DataFrame to save
        output_dir: Base output directory
        stage_name: Name of the stage (e.g., 'parse', 'clean', 'returns')
        partition_cols: Columns to partition by (e.g., ['date', 'sector'])

    Returns:
        Path to saved output
    """
    output_dir = Path(output_dir) / stage_name
    output_dir.mkdir(parents=True, exist_ok=True)

    if partition_cols and all(c in df.columns for c in partition_cols):
        # Partitioned save
        for partition_vals, partition_df in df.groupby(partition_cols):
            if not isinstance(partition_vals, tuple):
                partition_vals = (partition_vals,)

            # Create partition path
            partition_path = output_dir
            for col, val in zip(partition_cols, partition_vals):
                partition_path = partition_path / f"{col}={val}"
            partition_path.mkdir(parents=True, exist_ok=True)

            file_path = partition_path / "data.parquet"
            partition_df.drop(columns=partition_cols).to_parquet(file_path, index=False)

        print(f"Saved {stage_name} partitioned by {partition_cols} to {output_dir}")
        return output_dir
    else:
        # Single file
        file_path = output_dir / f"{stage_name}.parquet"
        df.to_parquet(file_path, index=False)
        print(f"Saved {stage_name} to {file_path} ({len(df)} rows)")
        return file_path


def load_stage_output(
    output_dir: Union[str, Path],
    stage_name: str,
    partition_cols: Optional[List[str]] = None,
    filters: Optional[List[tuple]] = None,
) -> pd.DataFrame:
    """
    Load a processing stage output.

    Args:
        output_dir: Base output directory
        stage_name: Name of the stage
        partition_cols: Partition columns (if partitioned)
        filters: Optional filters for partitioned reads

    Returns:
        Combined DataFrame
    """
    output_dir = Path(output_dir) / stage_name

    if partition_cols:
        # Partitioned read
        return pd.read_parquet(output_dir, filters=filters)
    else:
        # Single file
        file_path = output_dir / f"{stage_name}.parquet"
        if file_path.exists():
            return pd.read_parquet(file_path)
        else:
            raise FileNotFoundError(f"Stage output not found: {file_path}")


def atomic_write_json(data: Any, path: Union[str, Path]) -> bool:
    """
    Atomically write JSON file (write to temp, then rename).

    Args:
        data: Data to write
        path: Target path

    Returns:
        True if successful
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    temp_path = path.with_suffix('.tmp')
    try:
        with open(temp_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, default=str, ensure_ascii=False, indent=2)
        temp_path.replace(path)
        return True
    except Exception as e:
        if temp_path.exists():
            temp_path.unlink()
        print(f"Error writing {path}: {e}")
        return False


def read_json_safe(path: Union[str, Path]) -> Optional[Any]:
    """
    Safely read JSON file.

    Args:
        path: Path to JSON file

    Returns:
        Parsed data or None
    """
    path = Path(path)
    if not path.exists():
        return None
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error reading {path}: {e}")
        return None


def get_file_size_mb(path: Union[str, Path]) -> float:
    """Get file size in MB."""
    path = Path(path)
    if path.exists():
        return path.stat().st_size / (1024 * 1024)
    return 0.0


def get_dir_size_mb(path: Union[str, Path]) -> float:
    """Get directory size in MB."""
    path = Path(path)
    if not path.exists():
        return 0.0
    total = sum(f.stat().st_size for f in path.rglob('*') if f.is_file())
    return total / (1024 * 1024)


if __name__ == "__main__":
    # Quick test
    import tempfile

    with tempfile.TemporaryDirectory() as tmpdir:
        df = pd.DataFrame({'a': [1, 2, 3], 'b': [4, 5, 6]})
        path = Path(tmpdir) / "test.parquet"
        write_parquet_safe(df, path)
        loaded = read_parquet_safe(path)
        print(f"Original: {df.shape}, Loaded: {loaded.shape}")
        assert loaded.equals(df)

        # Test checkpoint
        save_checkpoint(df, tmpdir, "test_checkpoint", {"stage": "test"})
        loaded_cp = load_checkpoint(tmpdir, "test_checkpoint")
        print(f"Checkpoint loaded: {loaded_cp.shape}")
        assert loaded_cp.equals(df)

        print("All I/O tests passed!")