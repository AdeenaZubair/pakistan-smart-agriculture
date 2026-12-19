

# Pakistan Smart Agriculture System 🌾

## Overview

The **Pakistan Smart Agriculture System** is a data science and machine learning project designed to support agricultural decision-making in Pakistan.

The system analyzes historical crop production and rainfall data to predict next-season crop yields and evaluate crop suitability across different districts.

It focuses on five major crops:

- Wheat
- Rice
- Maize
- Cotton
- Sugarcane

## Key Features

- Historical crop production analysis.
- Rainfall analysis and integration.
- Data cleaning and preprocessing.
- Machine learning-based crop yield prediction.
- Crop suitability scoring.
- District-wise crop comparison.
- Interactive Streamlit web application.
- Power BI dashboards for data visualization.
- PDF report generation.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Pandas | Data processing |
| NumPy | Numerical operations |
| Scikit-learn | Machine learning |
| Random Forest | Final crop-wise prediction models |
| Joblib | Saving trained models |
| Streamlit | Interactive web application |
| Altair | Data visualization |
| Microsoft Power BI | Interactive dashboards |
| Google Colab | Model development and training |

## Machine Learning

The project evaluates three regression algorithms:

1. Linear Regression
2. Decision Tree Regressor
3. Random Forest Regressor

Random Forest was selected for the final crop-wise models based on validation results.

### Model Evaluation Metrics

- Mean Absolute Error (MAE)
- Root Mean Squared Error (RMSE)
- R-squared (R²)

The models are evaluated using a time-based data split to test their performance on unseen records.

## Project Workflow

1. Data Acquisition
2. Data Inspection
3. Data Cleaning and Filtering
4. District Name Standardization and Geographical Mapping
5. Rainfall Integration
6. Feature Engineering
7. Exploratory Data Analysis
8. Time-Based Training and Validation Split
9. Model Training and Hyperparameter Comparison
10. Model Selection and Final Testing
11. Model Saving using Joblib
12. Streamlit Application Integration
13. Crop Yield Estimation and Suitability Analysis
14. Power BI Visualization and Reporting

## Application Usage

Users can:

1. Select a province.
2. Select a district.
3. Choose a crop.
4. Enter pre-sowing rainfall.
5. View the estimated next-season crop yield.
6. Check the crop suitability score.
7. Explore historical yield, rainfall and production.
8. Compare other crops in the selected district.
9. Download a PDF report.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/AdeenaZubair/pakistan-smart-agriculture.git
```

### 2. Open the Project Folder

```bash
cd pakistan-smart-agriculture
```

### 3. Install Dependencies

```bash
py -m pip install -r requirements.txt
```

### 4. Run the Streamlit Application

```bash
py -m streamlit run app/app.py
```

*Note: Adjust the application path if `app.py` is located directly in the repository root.*

## Power BI Dashboards

The project includes three dashboard sections:

- **Overview:** Crop production, cultivated area and average yield.
- **Rainfall and Yield:** Rainfall patterns and their relationship with crop yield.
- **Model Results:** Model performance, prediction errors and baseline comparison.

The Power BI report is available in the `powerbi/` directory.

## Dataset

The project uses historical Pakistan crop production and rainfall datasets.

The prepared dataset contains 14,346 records covering five major crops across different districts and provinces.

## Limitations

- Rainfall data is available at division level rather than district level.
- Model performance varies between crops.
- Soil quality, irrigation, fertilizer, pests and financial viability are not directly included.
- Predictions are estimates and are not guaranteed future yields.

## Future Improvements

- Integrate soil quality and fertility information.
- Include irrigation and fertilizer-related features.
- Add temperature and other environmental variables.
- Improve district-level rainfall information.
- Expand the dataset to additional crops.
- Deploy the application online.

## Contributors

| Name | Contribution |
|---|---|
| Fatima Imran | Data Collection & Preprocessing |
| Adeena Zubair | Machine Learning & Model Evaluation |
| Zonesha | Application Development & Visualization |

## Course Information

**Course:** Data Science – Complex Computing Problem  
**Project:** Pakistan Smart Agriculture System  
**Instructor:** Mr. Mustajab  
**Department:** Computer Science, Air University, Kamra

---

**GitHub Repository:** https://github.com/AdeenaZubair/pakistan-smart-agriculture

**Note:** This project is developed for academic and educational purposes.