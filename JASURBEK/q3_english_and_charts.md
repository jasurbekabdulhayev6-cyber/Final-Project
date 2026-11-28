# Question 3: Sector Correlation & Extreme Market Days (English)

## Key Findings
- **Participating Q3 sectors:** `88` (sorted alphabetically by English sector name)
- **Overall mean / median pairwise Pearson correlation:** `0.3320` / `0.3277`
- **Extreme market days (`<= -1.24%` or `>= 1.53%`) mean correlation:** `0.5825` (`118` trading days)
- **Normal trading days mean correlation:** `0.1040` (`472` trading days)

## Color Legend for All Charts
- **`JASURBEK/q2_dispersion.png`:**
  - **Blue line:** Cross-sector return standard deviation (`%`) — captures full dispersion including sharp sector moves.
  - **Orange line:** Cross-sector mean absolute deviation / MAD (`%`) — captures robust typical spread across sectors.
- **`JASURBEK/q3_correlation.png` (`coolwarm` heatmap):**
  - **Red (`+1.0`):** Strong positive return correlation between two sectors.
  - **White (`0.0`):** Zero linear correlation between two sectors.
  - **Blue (`-1.0`):** Strong negative return correlation between two sectors.
- **`JASURBEK/q4_volume_spikes.png`:**
  - **Red bar:** Mean 1-day forward return after a volume spike (`20-day rolling z-score >= 2.0`).
  - **Gray bar:** Mean 1-day forward return on normal volume days (`z < 2.0`).
  - **Green bar:** Mean 5-day forward return after a volume spike (`z >= 2.0`).
  - **Light blue bar:** Mean 5-day forward return on normal volume days (`z < 2.0`).

## Participating Q3 Sectors (Sorted Alphabetically in English)

| # | English Sector Name | Cleaned Source Label |
|---|---|---|
| 1 | **"Deudieo Taimingi ...** | `"deudieo Taimingi ...` |
| 2 | **"Deudieo Taimingi ... [2]** | `"deudieo Taimingi ... [2]` |
| 3 | **"Deudieo Taimingi On...** | `"deudieo Taimingi On...` |
| 4 | **Aerospace & Defense** | `Ujuhanggonggwagukbang` |
| 5 | **Auto Parts** | `Jadongchabupum` |
| 6 | **Automobiles** | `Jadongcha` |
| 7 | **Baekhwajeomgwailbansangjeom** | `Baekhwajeomgwailbansangjeom` |
| 8 | **Bangsonggwaenteoteinmeonteu** | `Bangsonggwaenteoteinmeonteu` |
| 9 | **Banks** | `Eunhaeng` |
| 10 | **Biotechnology** | `Saengmulgonghak` |
| 11 | **Bokhapgieop** | `Bokhapgieop` |
| 12 | **Changeoptuja** | `Changeoptuja` |
| 13 | **Cheolgang** | `Cheolgang` |
| 14 | **Chulpan** | `Chulpan` |
| 15 | **Construction** | `Geonseol` |
| 16 | **Dagakhwadoensobijaseobiseu** | `Dagakhwadoensobijaseobiseu` |
| 17 | **Dagakhwadoentongsinseobiseu** | `Dagakhwadoentongsinseobiseu` |
| 18 | **Dambae** | `Dambae` |
| 19 | **Diseupeulreijangbimitbupum** | `Diseupeulreijangbimitbupum` |
| 20 | **Diseupeulreipaeneol** | `Diseupeulreipaeneol` |
| 21 | **Dorowacheoldounsong** | `Dorowacheoldounsong` |
| 22 | **Electrical Equipment** | `Jeongijangbi` |
| 23 | **Electrical Products** | `Jeongijepum` |
| 24 | **Eneojijangbimitseobiseu** | `Eneojijangbimitseobiseu` |
| 25 | **Eumryo** | `Eumryo` |
| 26 | **Film & Media Technology** | `Yeonghwatekeu` |
| 27 | **Gagu** | `Gagu` |
| 28 | **Gajeongyonggigiwayongpum** | `Gajeongyonggigiwayongpum` |
| 29 | **Gajeongyongpum** | `Gajeongyongpum` |
| 30 | **Gaseuyutilriti** | `Gaseuyutilriti` |
| 31 | **Geimenteoteinmeonteu** | `Geimenteoteinmeonteu` |
| 32 | **Geonchukjajae** | `Geonchukjajae` |
| 33 | **Geonchukjepum** | `Geonchukjepum` |
| 34 | **Geonganggwanrieopchemitseobiseu** | `Geonganggwanrieopchemitseobiseu` |
| 35 | **Geonganggwanrijangbiwayongpum** | `Geonganggwanrijangbiwayongpum` |
| 36 | **Gisul Hyeoksin...** | `Gisul Hyeoksin...` |
| 37 | **Gitageumyung** | `Gitageumyung` |
| 38 | **Gwanggo** | `Gwanggo` |
| 39 | **Gwanggo Deuriminsaiteu Biseut [1]** | `Gwanggo Deuriminsaiteu Biseut [1]` |
| 40 | **Gyoyukseobiseu** | `Gyoyukseobiseu` |
| 41 | **Haendeuset** | `Haendeuset` |
| 42 | **Haeunsa** | `Haeunsa` |
| 43 | **Hanggonghwamulunsonggwamulryu** | `Hanggonghwamulunsonggwamulryu` |
| 44 | **Hanggongsa** | `Hanggongsa` |
| 45 | **Healthcare Technology** | `Geonganggwanrigisul` |
| 46 | **Himdeul Ttae Utneun Ja... [3]** | `Himdeul Ttae Utneun Ja... [3]` |
| 47 | **Himdeul Ttae Utneun Jaga ...** | `Himdeul Ttae Utneun Jaga ...` |
| 48 | **Himdeul Ttae Utneun Jaga...** | `Himdeul Ttae Utneun Jaga...` |
| 49 | **Hotel,Reseutorang,Rejeo** | `Hotel,reseutorang,rejeo` |
| 50 | **Hwahak** | `Hwahak` |
| 51 | **Hwajangpum** | `Hwajangpum` |
| 52 | **Internet & Catalog Retail** | `Inteonetgwakatalrogeusomae` |
| 53 | **Itseobiseu** | `Itseobiseu` |
| 54 | **Jeongiyutilriti** | `Jeongiyutilriti` |
| 55 | **Jeonjajangbiwagigi** | `Jeonjajangbiwagigi` |
| 56 | **Jeonjajepum** | `Jeonjajepum` |
| 57 | **Jeonmunsomae** | `Jeonmunsomae` |
| 58 | **Jeunggwon** | `Jeunggwon` |
| 59 | **Jongiwamokjae** | `Jongiwamokjae` |
| 60 | **Kadeu** | `Kadeu` |
| 61 | **Keompyuteowajubyeongigi** | `Keompyuteowajubyeongigi` |
| 62 | **Machinery** | `Gigye` |
| 63 | **Multi-Utilities** | `Bokhapyutilriti` |
| 64 | **Munguryu** | `Munguryu` |
| 65 | **Museontongsinseobiseu** | `Museontongsinseobiseu` |
| 66 | **Muyeokhoesawapanmaeeopche** | `Muyeokhoesawapanmaeeopche` |
| 67 | **Non-ferrous Metals** | `Bicheolgeumsok` |
| 68 | **Panmaeeopche** | `Panmaeeopche` |
| 69 | **Pharmaceuticals** | `Jeyak` |
| 70 | **Pojangjae** | `Pojangjae` |
| 71 | **Real Estate** | `Budongsan` |
| 72 | **Rejeoyongjangbiwajepum** | `Rejeoyongjangbiwajepum` |
| 73 | **Saengmyeongboheom** | `Saengmyeongboheom` |
| 74 | **Saengmyeonggwahakdogumitseobiseu** | `Saengmyeonggwahakdogumitseobiseu` |
| 75 | **Samseongjunggongeop** | `Samseongjunggongeop` |
| 76 | **Samuyongjeonjajepum** | `Samuyongjeonjajepum` |
| 77 | **Sangeopseobiseuwagonggeuppum** | `Sangeopseobiseuwagonggeuppum` |
| 78 | **Semiconductors & Semiconductor Equipment** | `Bandochewabandochejangbi` |
| 79 | **Seokyuwagaseu** | `Seokyuwagaseu` |
| 80 | **Seomyu,Uiryu,Sinbal,Hohwapum** | `Seomyu,uiryu,sinbal,hohwapum` |
| 81 | **Shipbuilding** | `Joseon` |
| 82 | **Sikpum** | `Sikpum` |
| 83 | **Sikpumgwagibonsikryopumsomae** | `Sikpumgwagibonsikryopumsomae` |
| 84 | **Sonhaeboheom** | `Sonhaeboheom` |
| 85 | **Sopeuteuweeo** | `Sopeuteuweeo` |
| 86 | **Tongsinjangbi** | `Tongsinjangbi` |
| 87 | **Unsonginpeura** | `Unsonginpeura` |
| 88 | **Yangbanghyangmidieowaseobiseu** | `Yangbanghyangmidieowaseobiseu` |
