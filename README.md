# Olist: Which Sellers Need a Warning?

## Research goal
Find which sellers the Olist marketplace (Brazil) should warn, based on late deliveries they contributed to and bad reviews, and use sales value to decide whom to contact first.

## Live app
https://olist-seller-warnings-nh4pirhoa6y7appfugog3xe.streamlit.app/

The first time, open the Sign up tab. Accounts on the online app may be erased when it restarts, so sign up again if login fails.

## Dataset
Link: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Download and unzip it, then put the CSV files in a folder named `data` in the main project folder.

## Files
- `script/explore.py`: first look at the orders data and missing values
- `script/cleaning.py`: cleans the data, measures delays and ranks sellers
- `script/database.py`: loads the data into SQLite and runs the SQL queries
- `script/plots.py`: chart functions
- `script/matrix.py`: NumPy matrix operations (seller risk score and correlation matrix)
- `script/auth.py`: sign up and log in (passwords are stored only as salted hashes)
- `app.py`: Streamlit dashboard
- `requirements.txt`: required packages

## How to run
Run all commands from the main project folder (Python 3.15 was used).

1. `python -m pip install -r requirements.txt`
2. `python script/explore.py` (optional)
3. `python script/cleaning.py`
4. `python script/database.py`
5. `python script/plots.py`
6. `python script/matrix.py`

## Run the Streamlit app
`python -m streamlit run app.py`

On first use, open the Sign up tab (name, surname, date of birth, email, password), then log in.

## Data notes and rules
- No table has duplicate rows.
- 8 orders are marked "delivered" but have no delivery date, and 6 "canceled" orders have one. Only delivered orders with a delivery date are analysed (96,470).
- Prices are skewed (mean 120.65, median 74.99). 8,427 price outliers (IQR rule) are kept because they look like real expensive products.
- An order is late if it arrives after the estimated day. The time of day is ignored.
- A delay is "serious" from 3 days, because the average review score falls below 3 there.
- A seller "missed the deadline" if the parcel reached the carrier after the shipping limit date.
- Sellers are judged only with 100+ orders (210 of 2,970).
- "Watch": (late rate above 8% and missed deadlines above 10%) or score below 3.0.
- "Urgent": late rate above 15%, missed deadlines above 10% and score below 3.0.
- The limits are my own choices, not tested standards.

## Which ranking to use
The warning rules decide who is warned. Inside each level, sellers with higher sales are contacted first. The NumPy risk score is only a second check.
The risk score weights are my own choice: late rate 0.5, review score -0.3 (a higher score means less risk) and sales 0.2.

## Main findings
- 6,534 orders (6.77%) were late.
- Average review score: 4.29 on time, 3.51 with a small delay, 1.94 with a serious delay.
- The late rate was highest in March 2018 (19.0%).
- Sellers missed their deadline in 27.7% of late orders, but only 7.6% of on-time orders.
- 1 seller needs an urgent warning, 28 should be watched and 181 are ok.
- Contact seller 1ca7 first: late rate 16.7%, missed deadlines 50.9%, score 2.39. It also ranks first in the risk score.
- All 389 orders from state MA come from one seller (06a2).

## Limitation
A missed shipping deadline does not prove that the seller caused the whole delay. Many late orders were handed over on time.

1,275 orders have more than one seller. The data does not show which seller caused a delay, so every seller in a late order gets the late delivery and the review score. This can be unfair to sellers who did nothing wrong.