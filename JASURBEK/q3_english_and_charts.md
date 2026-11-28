# Question 3 (English): Sector Correlation & Extreme Market Days

## Summary of Question 3 Findings
- **Participating Q3 sectors:** `88`
- **Overall mean / median pairwise Pearson correlation:** `0.3320` / `0.3277`
- **Extreme market days (`<= -1.24%` or `>= 1.53%`) mean correlation:** `0.5825` (`118` trading days)
- **Normal trading days mean correlation:** `0.1040` (`472` trading days)
- **Takeaway:** Sector co-movement increases markedly on extreme market days (`0.5825`) compared to normal days (`0.1040`).

## Color Legend Across All Charts
- **`JASURBEK/q2_dispersion.png`:**
  - **Blue line:** Daily cross-sector return standard deviation (`%`), capturing total dispersion including large sector swings.
  - **Orange line:** Daily cross-sector mean absolute deviation / MAD (`%`), capturing robust typical spread across sectors.
- **`JASURBEK/q3_correlation.png` (`coolwarm` heatmap):**
  - **Red (`+1.0`):** Strong positive return correlation between two sectors.
  - **White (`0.0`):** No linear correlation between two sectors.
  - **Blue (`-1.0`):** Strong negative (inverse) return correlation between two sectors.
- **`JASURBEK/q4_volume_spikes.png`:**
  - **Red bar:** Mean 1-day forward return following a volume spike (`20-day rolling z-score >= 2.0`).
  - **Gray bar:** Mean 1-day forward return on normal volume days (`z < 2.0`).
  - **Green bar:** Mean 5-day forward return following a volume spike (`z >= 2.0`).
  - **Light blue bar:** Mean 5-day forward return on normal volume days (`z < 2.0`).

## Participating Q3 Sectors Translation (English & Korean Only)

| # | Cleaned Sector (Romanized) | English Translation | Korean (`한글`) |
|---|---|---|---|
| 1 | `"deudieo Taimingi ...` | **"deudieo Taimingi ...** | `N/A` |
| 2 | `"deudieo Taimingi ... [2]` | **"deudieo Taimingi ... [2]** | `N/A` |
| 3 | `"deudieo Taimingi On...` | **"deudieo Taimingi On...** | `N/A` |
| 4 | `Baekhwajeomgwailbansangjeom` | **Baekhwajeomgwailbansangjeom** | `N/A` |
| 5 | `Bandochewabandochejangbi` | **Semiconductors & Semiconductor Equipment** | `반도체와반도체장비` |
| 6 | `Bangsonggwaenteoteinmeonteu` | **Bangsonggwaenteoteinmeonteu** | `N/A` |
| 7 | `Bicheolgeumsok` | **Non-ferrous Metals** | `비철금속` |
| 8 | `Bokhapgieop` | **Bokhapgieop** | `N/A` |
| 9 | `Bokhapyutilriti` | **Multi-Utilities** | `복합유틸리티` |
| 10 | `Budongsan` | **Real Estate** | `부동산` |
| 11 | `Changeoptuja` | **Changeoptuja** | `N/A` |
| 12 | `Cheolgang` | **Cheolgang** | `N/A` |
| 13 | `Chulpan` | **Chulpan** | `N/A` |
| 14 | `Dagakhwadoensobijaseobiseu` | **Dagakhwadoensobijaseobiseu** | `N/A` |
| 15 | `Dagakhwadoentongsinseobiseu` | **Dagakhwadoentongsinseobiseu** | `N/A` |
| 16 | `Dambae` | **Dambae** | `N/A` |
| 17 | `Diseupeulreijangbimitbupum` | **Diseupeulreijangbimitbupum** | `N/A` |
| 18 | `Diseupeulreipaeneol` | **Diseupeulreipaeneol** | `N/A` |
| 19 | `Dorowacheoldounsong` | **Dorowacheoldounsong** | `N/A` |
| 20 | `Eneojijangbimitseobiseu` | **Eneojijangbimitseobiseu** | `N/A` |
| 21 | `Eumryo` | **Eumryo** | `N/A` |
| 22 | `Eunhaeng` | **Banks** | `은행` |
| 23 | `Gagu` | **Gagu** | `N/A` |
| 24 | `Gajeongyonggigiwayongpum` | **Gajeongyonggigiwayongpum** | `N/A` |
| 25 | `Gajeongyongpum` | **Gajeongyongpum** | `N/A` |
| 26 | `Gaseuyutilriti` | **Gaseuyutilriti** | `N/A` |
| 27 | `Geimenteoteinmeonteu` | **Geimenteoteinmeonteu** | `N/A` |
| 28 | `Geonchukjajae` | **Geonchukjajae** | `N/A` |
| 29 | `Geonchukjepum` | **Geonchukjepum** | `N/A` |
| 30 | `Geonganggwanrieopchemitseobiseu` | **Geonganggwanrieopchemitseobiseu** | `N/A` |
| 31 | `Geonganggwanrigisul` | **Healthcare Technology** | `건강관리기술` |
| 32 | `Geonganggwanrijangbiwayongpum` | **Geonganggwanrijangbiwayongpum** | `N/A` |
| 33 | `Geonseol` | **Construction** | `건설` |
| 34 | `Gigye` | **Machinery** | `기계` |
| 35 | `Gisul Hyeoksin...` | **Gisul Hyeoksin...** | `N/A` |
| 36 | `Gitageumyung` | **Gitageumyung** | `N/A` |
| 37 | `Gwanggo` | **Gwanggo** | `N/A` |
| 38 | `Gwanggo Deuriminsaiteu Biseut [1]` | **Gwanggo Deuriminsaiteu Biseut [1]** | `N/A` |
| 39 | `Gyoyukseobiseu` | **Gyoyukseobiseu** | `N/A` |
| 40 | `Haendeuset` | **Haendeuset** | `N/A` |
| 41 | `Haeunsa` | **Haeunsa** | `N/A` |
| 42 | `Hanggonghwamulunsonggwamulryu` | **Hanggonghwamulunsonggwamulryu** | `N/A` |
| 43 | `Hanggongsa` | **Hanggongsa** | `N/A` |
| 44 | `Himdeul Ttae Utneun Ja... [3]` | **Himdeul Ttae Utneun Ja... [3]** | `N/A` |
| 45 | `Himdeul Ttae Utneun Jaga ...` | **Himdeul Ttae Utneun Jaga ...** | `N/A` |
| 46 | `Himdeul Ttae Utneun Jaga...` | **Himdeul Ttae Utneun Jaga...** | `N/A` |
| 47 | `Hotel,reseutorang,rejeo` | **Hotel,reseutorang,rejeo** | `N/A` |
| 48 | `Hwahak` | **Hwahak** | `N/A` |
| 49 | `Hwajangpum` | **Hwajangpum** | `N/A` |
| 50 | `Inteonetgwakatalrogeusomae` | **Internet & Catalog Retail** | `인터넷과카탈로그소매` |
| 51 | `Itseobiseu` | **Itseobiseu** | `N/A` |
| 52 | `Jadongcha` | **Automobiles** | `자동차` |
| 53 | `Jadongchabupum` | **Auto Parts** | `자동차부품` |
| 54 | `Jeongijangbi` | **Electrical Equipment** | `전기장비` |
| 55 | `Jeongijepum` | **Electrical Products** | `전기제품` |
| 56 | `Jeongiyutilriti` | **Jeongiyutilriti** | `N/A` |
| 57 | `Jeonjajangbiwagigi` | **Jeonjajangbiwagigi** | `N/A` |
| 58 | `Jeonjajepum` | **Jeonjajepum** | `N/A` |
| 59 | `Jeonmunsomae` | **Jeonmunsomae** | `N/A` |
| 60 | `Jeunggwon` | **Jeunggwon** | `N/A` |
| 61 | `Jeyak` | **Pharmaceuticals** | `제약` |
| 62 | `Jongiwamokjae` | **Jongiwamokjae** | `N/A` |
| 63 | `Joseon` | **Shipbuilding** | `조선` |
| 64 | `Kadeu` | **Kadeu** | `N/A` |
| 65 | `Keompyuteowajubyeongigi` | **Keompyuteowajubyeongigi** | `N/A` |
| 66 | `Munguryu` | **Munguryu** | `N/A` |
| 67 | `Museontongsinseobiseu` | **Museontongsinseobiseu** | `N/A` |
| 68 | `Muyeokhoesawapanmaeeopche` | **Muyeokhoesawapanmaeeopche** | `N/A` |
| 69 | `Panmaeeopche` | **Panmaeeopche** | `N/A` |
| 70 | `Pojangjae` | **Pojangjae** | `N/A` |
| 71 | `Rejeoyongjangbiwajepum` | **Rejeoyongjangbiwajepum** | `N/A` |
| 72 | `Saengmulgonghak` | **Biotechnology** | `생물공학` |
| 73 | `Saengmyeongboheom` | **Saengmyeongboheom** | `N/A` |
| 74 | `Saengmyeonggwahakdogumitseobiseu` | **Saengmyeonggwahakdogumitseobiseu** | `N/A` |
| 75 | `Samseongjunggongeop` | **Samseongjunggongeop** | `N/A` |
| 76 | `Samuyongjeonjajepum` | **Samuyongjeonjajepum** | `N/A` |
| 77 | `Sangeopseobiseuwagonggeuppum` | **Sangeopseobiseuwagonggeuppum** | `N/A` |
| 78 | `Seokyuwagaseu` | **Seokyuwagaseu** | `N/A` |
| 79 | `Seomyu,uiryu,sinbal,hohwapum` | **Seomyu,uiryu,sinbal,hohwapum** | `N/A` |
| 80 | `Sikpum` | **Sikpum** | `N/A` |
| 81 | `Sikpumgwagibonsikryopumsomae` | **Sikpumgwagibonsikryopumsomae** | `N/A` |
| 82 | `Sonhaeboheom` | **Sonhaeboheom** | `N/A` |
| 83 | `Sopeuteuweeo` | **Sopeuteuweeo** | `N/A` |
| 84 | `Tongsinjangbi` | **Tongsinjangbi** | `N/A` |
| 85 | `Ujuhanggonggwagukbang` | **Aerospace & Defense** | `우주항공과국방` |
| 86 | `Unsonginpeura` | **Unsonginpeura** | `N/A` |
| 87 | `Yangbanghyangmidieowaseobiseu` | **Yangbanghyangmidieowaseobiseu** | `N/A` |
| 88 | `Yeonghwatekeu` | **Film & Media Technology** | `영화테크` |
