# bridge-bid-advisor

把橋牌 SAYC 叫牌制度寫成程式讀得懂的規則表，並拿 WBridge5 的實際叫品來驗證。目標是做出叫牌顧問；目前只有規則表和驗證工具，還不能輸入一手牌得到建議。

## 內容

| 檔案 | 說明 |
|---|---|
| `sayc.csv` | 依 SAYC 手冊和通行慣例整理的規則 |
| `sayc_wb.csv` | 同一套規則，再依 WBridge5 的叫法校正 |
| `check_system.py` | 檢查欄位格式，以及每種點力和牌型是否都有叫品可叫 |
| `validate_wb.py` | 比對規則和 WBridge5 的實際叫品 |
| `openspiel-bridge/` | 10,000 副 WBridge5 牌局 |

涵蓋開叫，以及對手沒插叫時的第一次應叫。開叫者再叫和競叫還沒做，所有規則都是草稿。

## 使用

需要 Python 3.8 以上，不用安裝套件。

```bash
python3 check_system.py sayc_wb.csv
python3 validate_wb.py sayc_wb.csv openspiel-bridge/test.txt --from 5000
```

加上 `-v` 會列出最常不一致的叫品。

## 目前結果

校正只用前 5,000 副，下表用後 5,000 副測試。數字是 WBridge5 的叫品符合規則的比例。

| | `sayc.csv` | `sayc_wb.csv` |
|---|---|---|
| 開叫 | 88.9% | 92.6% |
| 應叫 | 81.8% | 87.7% |

## 資料來源

牌局由 Yves Costel 的 [WBridge5](http://www.wbridge5.com/) 產生，經 [OpenSpiel](https://github.com/google-deepmind/open_spiel) 整理，原始說明見 `openspiel-bridge/README.txt`。
