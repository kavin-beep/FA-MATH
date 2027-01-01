# Crypto Volatility Visualizer

**Simulating Market Swings with Mathematics for AI and Python**

Hi, I am Kavin K from Jain Vidyalaya. This is my project for Mathematics for AI-I (FA-1 and FA-2).

| | Link |
|---|---|
| **Live app** | https://fa-math-f95zsyhfogjgctxyakmk3a.streamlit.app |
| **FA-1 storyboard (Canva)** | https://canva.link/g6crv8jkki03s48 |
| **Storyboard files** | [PDF](storyboard/MathsAI_FA1_Storyboard.pdf) and [PowerPoint](storyboard/MathsAI_FA1_Storyboard.pptx) |
| **Code** | https://github.com/kavin-beep/FA-MATH |

## Why I made this

Crypto prices jump up and down a lot, and a normal price chart only shows *that* they move. I wanted to show *why* a price
can move like that, using maths I can control. So I built an app that makes a price line out of three parts: a wave, a trend
and random shocks. You can change each part with a slider and see what it does.

After that I wanted to check my idea against the real world, so I also used the real Bitcoin data that came with the brief.

## What I built

I split the app into five pages, because each page answers one question.

| Page | The question | What I did |
|---|---|---|
| **Simulator** | What makes a price swing? | I made sliders for amplitude, frequency, drift, noise and time. You can pick a sine wave, a cosine wave, random noise or all of them combined. The chart and the key measures change straight away, and a short text explains what changed. |
| **Compare** | What is the difference between a stable and a volatile coin? | I put two coins side by side. They share the same pattern, frequency, drift and random seed, so only the amplitude and the noise are different. |
| **Real BTC Data** | Does real Bitcoin behave like this? | I made four charts from the real data, with filters for the dates and the interval. Each chart has an explanation that updates with the filters. |
| **Data Prep** | How did I clean the data? | I show every cleaning step on the real file, one by one. |
| **Learn the Maths** | How does the maths work? | I explain sine and cosine, the integral, random noise and the Volatility Index with small interactive charts. |

## The maths I used

$$P(t) = P_0 + A\sin\left(\frac{2\pi f t}{T}\right) + \int_0^t \mu\,d\tau + \sigma\,\varepsilon(t)$$

| Slider | Symbol | The maths | Why I used it |
|---|---|---|---|
| Amplitude | A | height of the sine or cosine wave | It controls how big the swings are |
| Frequency | f | number of waves in the window (period = T/f) | It controls how fast the price swings |
| Drift | μ | ∫μ dt = μt, added up over time with the trapezoid rule | It gives the price a slow trend up or down |
| Noise | σ | σ·ε, where ε ~ N(0, 1). For "random noise" and "combined" I also add a random walk and a few rare jumps | Real markets get sudden shocks that no wave can show |
| Time horizon | T | length of the simulation in days | It sets how long we watch the price |

I measure every price line with these two numbers:

- **Volatility Index:** the standard deviation of the percentage changes (day to day in the simulator). I used percentages and
  not plain price changes because a $5 move means a lot for a $50 coin and almost nothing for Bitcoin.
- **Average Drift:** the slope of the best-fit straight line through the price (least squares).

### What I changed from my FA-1 plan

- **Average Drift.** In FA-1 I planned to use (last price − first price) / T. I changed it because that uses only two points,
  so one random shock on the last day could change the answer a lot. The best-fit line uses every point.
- **Data Prep page.** This was not in my plan. I added it so that anyone can see and try the cleaning inside the app, and not
  only read about it.

## My charts and what they show

These numbers are for the default settings. In the app the explanations are worked out again when you change a filter.

**1. Simulated price.** I added a sine wave (amplitude 5, three waves), a drift of +0.20 per day and random noise. The dashed line
is the integral of the drift: 0.20 × 100 days = +20.

![Simulated price with its trend line](docs/simulator.png)

**2. Stable coin and volatile coin.** I changed only the amplitude (1 and 20) and the noise (0.3 and 6). The Volatility Index goes
from 0.50% to 9.74%. I used the same y-axis for both charts because with different axes the stable coin would look just as wild.

![Stable and volatile coin side by side](docs/compare.png)

**3. Bitcoin close price (March 2025, hourly).** The month ends only 1.5% lower than it started, but on the way the price fell 17.8%
from its peak. This is why I look at volatility and not only at the start and the end.

![Bitcoin close price over time](docs/price.png)

**4. High vs Low.** The gap between the two lines is the volatility inside each hour. It is 0.83% on average and 7.68% in the
wildest hour.

![High and low price with the range below](docs/high_low.png)

**5. Volume.** When more Bitcoin is traded, the price usually moves more (correlation r = 0.69). In the busiest tenth of hours
the price moved 1.22% on average, against 0.35% in the rest.

![Trading volume and size of the price change](docs/volume.png)

**6. Stable and volatile periods.** I call an hour volatile when the standard deviation of the last 24 hourly changes is in the top
quarter. All the volatile parts are in the first half of the month, and the second half is calm.

![Stable and volatile periods](docs/stable_volatile.png)

## How I cleaned the data

The file from the brief is `btcusd_1-min_data.csv`. One row is one minute of trading. It has 7,163,677 rows, from 1 Jan 2012 to
15 Aug 2025.

| Column | What it means | What I used it for |
|---|---|---|
| `Timestamp` | The moment the minute starts, in Unix seconds | The date on every time axis |
| `Open` | The first price | The start of each candle |
| `High` | The highest price | The top line in High vs Low |
| `Low` | The lowest price | The bottom line in High vs Low |
| `Close` | The last price | My main price line, and the volatility. I chose Close because it is the value most people use as *the* Bitcoin price |
| `Volume` | How much Bitcoin was traded, in BTC | The volume bars |

1. **I made the file smaller.** It is 357 MB, which is too big for GitHub. So I wrote `prepare_data.py`, which cuts it into two files:
   the raw 1-minute rows for 1 Feb to 30 Apr 2025 (127,000 rows), and the whole history as daily prices (4,976 rows).
2. **I looked at the data first** with `head()`, `shape` and `dtypes`.
3. **I changed the timestamp into a real date** with `pd.to_datetime(..., unit="s")`, because nobody can read Unix seconds.
4. **I looked for missing data.** There were no blank cells, but when I compared the rows with a full list of minutes I found
   **1,160 missing minutes on 15 March 2025, between 00:00 and 19:21**. I drop them by default, because filling them in would make up prices that
   are not in the data. You can also try forward-fill and interpolation in the app and see the difference.
5. **I checked for mistakes**, like duplicate rows or a High that is lower than the Low.
6. **I renamed `Close` to `Price`**, took one month (March 2025) and grouped it by hour, because 1-minute data is too crowded to read.

I did the same steps on the full file in `data_preparation.ipynb`.

## Why it looks like this

I did not want another plain dashboard. My idea was **a machine that manufactures a price**: the cycle, the trend and the shocks
go in, and a price comes out. That is the same thing my formula does.

- **One 3D machine on each page.** I drew each machine from the numbers on its page. In the Simulator you can press or drag the machine
  and the sliders change too.
- **Two colours with a meaning.** Blue always means calm or up. Orange always means volatile or down. I kept this the same
  everywhere so you learn it once.
- **Charts that move.** When you move a slider the old line changes into the new one, so you can see what the slider did. They are
  all Plotly charts, so hover, zoom and pan still work.
- **A scroll story.** When you scroll in the Simulator, the parts of P(t) are drawn one by one and then added together.
- **A sketch pad.** You can draw your own 100 days of prices, and the page measures your line with the same formulas.
- **A Motion switch.** Some people do not like a lot of movement, so I added a switch in the sidebar that turns it off. The app
  also works with the keyboard.

## Where each part of the brief is

| Brief | Where I did it |
|---|---|
| **Stage 4:** load the data, first rows, shape, column types | Data Prep, steps 1 and 2 |
| What each column means, and why Close is the main column | Data Prep, steps 2 and 6 |
| Convert Timestamp to a date | Data Prep, step 3 |
| Missing data: drop or fill | Data Prep, step 4 (three methods to compare) |
| Rename columns, take a subset | Data Prep, steps 6 and 7 |
| **Stage 5:** price over time, High vs Low, volume, stable vs volatile | Real BTC Data, four Plotly charts with explanations |
| **Stage 6:** pattern, amplitude, frequency and drift controls | Simulator, sidebar |
| Live charts, Volatility Index, Average Drift | Simulator, main panel |
| Stable and volatile coin side by side | Compare |
| **Stage 7:** `app.py`, `requirements.txt`, GitHub, Streamlit Cloud | This repository and the live app |

## My files

```
app.py                     # the app: maths, data cleaning, pages and charts
ui.py                      # the parts of the page that app.py uses (titles, machines, number cells, chart style)
web/                       # the style sheet and the JavaScript for the 3D machines, charts and motion
requirements.txt           # the libraries I used
data/                      # the two small data files
docs/                      # the chart pictures in this README
storyboard/                # my FA-1 storyboard as PDF and PowerPoint
data_preparation.ipynb     # my notebook with the cleaning and the charts on the full file
prepare_data.py            # makes the files in data/ from the big CSV
.streamlit/config.toml     # colours and fonts
```

## How to run it

The easiest way is the [live app](https://fa-math-f95zsyhfogjgctxyakmk3a.streamlit.app). To run it on your own computer:

```bash
pip install -r requirements.txt
streamlit run app.py
```

I deployed it on Streamlit Community Cloud, as the brief asks. It reads the code straight from this repository, so when I push a
change here, the live app updates by itself.

---
*I made this with Python, pandas, NumPy, Plotly and Streamlit. The simulations are only for learning and are not financial advice. The
chart animations load plotly.js from the internet, so you need to be online.*
