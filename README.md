# PaisaPilot
Spend it right, before you spend it.

A co-pilot that turns a campaign goal and budget into a creator spending plan the manager can
question, change and approve. Built for EnCode "Spend It Right" (E-Cell IIT Guwahati, Live2.ai).

Live prototype: https://paisapilot.streamlit.app/

## System design
```
Manager's message -> Gemini (intent and topic words; word rules as backup)
                  -> our code (budget, creator choice, all money and view figures)
videos_all.csv -> train_v6.py (CatBoost) -> make_app_data.py (ranges, anonymous names) -> app.py
```
| Role | What it does |
|---|---|
| Trend Scout | Change in each topic's share of video titles, last 60 days against the 60 before |
| Influencer Intel | CatBoost correction to each creator's recent median views |
| Campaign Auditor | Flags unusual like rates, caps any creator at 20%, trial round first, stress test |

These are three roles inside one program, not three separate AI services.

## Run it
You need your own data: `videos_all.csv` with the columns `creator, video_id, published, title,
duration, views, likes, comments, subscribers_now, collected_at, category`
(categories: skincare, fitness, food, drinks).
```
pip install -r requirements.txt
python train_v6.py
python make_app_data.py
```
Copy `app.py` into the new `app_v6` folder, then:
```
cd app_v6
python -m streamlit run app.py
```
For the AI features, put a Gemini API key in `app_v6/gemini_key.txt`. Without one the app uses
simple word rules.

## Reproduce the tests
| Command | Test |
|---|---|
| `python train_v6.py` | Train on older videos, test on newer; recent median baseline |
| `python avg_v6.py` | Recent average baseline |
| `python boot_v6.py` | Bootstrap interval, V6 against the baseline |
| `python make_app_data.py` | Range coverage; our picks against the most-followed creators |
| `python llm_test_v6.py` | V6 against a language model guess and both baselines (needs a Gemini key) |

## Results (20,340 videos, 140 creators; 2,491 test videos)
Error is a "times" factor; lower is better.

| Method | Mean | Median |
|---|---|---|
| Creator's recent average | 3.401x | 2.588x |
| Recent median | 2.598x | 1.974x |
| V6 | 2.563x | 1.953x |

* The mean improvement over the median holds up in a bootstrap; the median improvement is not proven.
* Range coverage (target 80%): skincare 82.2%, fitness 80.2%, food 74.5%, drinks 74.3%.

### Language-model comparison
Same 241 later videos from 122 creators for every method.

| Method | Mean | Median |
|---|---|---|
| V6 | 2.825x | 2.185x |
| Creator's recent median | 2.909x | 2.300x |
| Language model guess | 3.079x | 2.401x |
| Creator's recent average | 3.706x | 2.811x |

V6 had the lowest error here, but it is **not clearly better than the language model**: the 95%
range for the gap is -0.03 to +0.61, which includes zero.

## Limits
* Creator prices are **simulated** (Rs 0.10 per subscriber, limited to Rs 5,000 to 2,00,000).
* Views were collected after publication, so results are retrospective and likely optimistic.
* The test set was reused across model versions.

## Data
Data, trained model files and keys are not included. Creator names are replaced by numbers in the
app. We have not confirmed with YouTube that predictions from its data are permitted.
