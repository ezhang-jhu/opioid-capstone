# Opioid Pills Shipped per Person in US Counties, 2006-2014

Emily Zhang

Biomedical Data Science (EN.585.771), Capstone Project

Live app: https://ezhang-opioid-capstone.streamlit.app

Video: https://drive.google.com/file/d/1D9cLWt1r0u7uIQh4S5vSf6L2khOTEnk6/view?usp=sharing

Slide deck: https://docs.google.com/presentation/d/1SmuVY1vvQEkohvjNEqo24dKqsUJRSbFHyDhNgLiE-cs/edit?usp=sharing

## About

For my capstone, I built a Streamlit app that looks at how many prescription opioid pills were shipped to each US county between 2006 and 2014. I used the DEA ARCOS data released by the Washington Post (which we worked with in HW4), along with county population and land area from the Census.

## How to use the app

The app has three sections. Instructions are also in the sidebar.

1. Map: move the year slider to change the year, and hover over a county to see its population and pills per person.
2. State trends: pick a state from the dropdown to compare it to the whole US. The table below shows that state's top 10 counties for the year on the slider.
3. Model: shows the results of my two regression models. You can enter a state, population density, and year to get a predicted value.

To run it locally: `pip install -r requirements.txt` and then `streamlit run app.py`.

## Data cleaning

- I divided pills shipped by county population to get pills per person. Raw totals mostly just show which counties are bigger.
- I removed US territories (Puerto Rico, Guam, etc.) and rows with no county listed, since these aren't in the population data.
- Montgomery County, AR was missing its FIPS code. I added it, but the county isn't in the census file at all, so I had to drop it. Two Alaska boroughs also didn't match because their codes changed. In total I dropped 27 county-years (about 0.1% of the data).
- Some values are very high (Norton City, VA had 380 pills per person in 2014). I checked these and kept them because they match known opioid hotspots and aren't data errors.
- The final dataset has 26,980 county-years.

## Findings

- Nationally, pills per person went from 27.5 in 2006 up to 40.6 in 2011, then dropped to 37.0 by 2014.
- The highest counties are mostly in Appalachia (WV, KY, TN), with some in Nevada and Oregon. West Virginia was about 25-35 pills per person above the US average every year.
- A regression using population density and year only explained 8% of the variation (R² = 0.08). Adding state brought it up to 29% (R² = 0.29), so where a county is matters more than how rural it is. I centered the year variable and clustered standard errors by county because each county shows up 9 times.

## Limitations

The data records where pills were shipped (the pharmacy's county), not where patients live, so small towns with a big regional pharmacy can look extreme. Even the better model leaves most of the variation unexplained.

## Files

- `app.py`: the Streamlit app
- `analysis.ipynb` and `analysis.pdf`: data cleaning and models (the PDF shows the plots)
- `opioid_clean.csv`: cleaned data used by the app
- `county_annual.csv`, `county_pop_arcos.csv`, `land_area.csv`: original data
- `requirements.txt`: packages needed

AI use is described in [Disclosure.txt](Disclosure.txt).
