# PaisaPilot
Spend it right, before you spend it.

A co-pilot that turns a campaign goal and budget into a creator spending plan the manager can
question, change and approve. Built for EnCode "Spend It Right" (E-Cell IIT Guwahati, Live2.ai).

## System design
```
Manager's message -> Gemini (finds intent and topic words; rules as backup)
                  -> our code (budget, creator choice, all money and view figures)
videos.csv -> train.py (LightGBM, low / middle / high views) -> test_predictions.csv -> app.py
```
| Role | What it does |
|---|---|
| Trend Scout | Change in each topic's share of video titles, last 60 days against the 60 before |
| Influencer Intel | Model trained on past videos. Creators are ranked by cautious views per rupee |
| Campaign Auditor | Flags unusual like rates, caps any creator at 20%, trial round first, stress test |

These are three roles inside one program, not three separate AI services.

## Run it
```
pip install -r requirements.txt
```
Choose your data:
* Sample (made up, no key needed): `python make_sample.py`
* Real: put a YouTube Data API key in `key.txt`, then `python collect.py`

Then:
```
python train.py
python -m streamlit run app.py
```
`train.py` replaces the `model_*.txt` files. For the AI features, put a Gemini API key in
`gemini_key.txt`. Without a working key the app falls back to simple word rules.

## Reproduce the tests
| Command | Test |
|---|---|
| `python train.py` | Train on older, test on newer; recent average; 80% range |
| `python experiment.py` | Choice of model inputs, on the validation period |
| `python llm_test.py` | Model against a language model's guesses |
| `python compare.py` | Model picking against recent-median picking |
| `python picks_test.py` | Our picks against the most-followed creators |

## Results on our data (7,203 videos, 50 creators)
Split: 4093 train, 877 calibrate, 877 test. Typical error is a "times" factor; lower is better.

* Model 1.903x, recent average 2.61x, recent median 1.897x. The model does not beat the median.
* 80.5% of test results fell inside the 80% range.
* On 161 test videos: model 1.954x, Gemini 3.1 Flash-Lite 2.237x, recent median 1.945x,
  recent average 2.493x. The gap between model and language model is not statistically clear.
* Picking by model against picking by median, 200 samples: 87 wins, 31 ties, 82 losses.
* Against most-followed, 200 draws: 6 lakh 195 wins, 5 losses; 10 lakh 199 wins, 1 loss;
  2 lakh, both plans identical. The draws reuse the same plans and creators.

## Limits
* Creator prices are **simulated** (Rs 0.10 per subscriber, limited to Rs 5,000 to 2,00,000).
  The win over most-followed may come largely from this assumption.
* View and subscriber counts were collected after the planning date, so results may be optimistic.
* A like-rate flag is a reason to check, not proof of anything.

## Data
Real data is not included because of YouTube's API data rules. Creator names are replaced by
numbers in the app. A new collection will differ, so your numbers will not match ours exactly.
We have not confirmed with YouTube that predictions from its data are permitted.
