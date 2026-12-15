# Insightlytics

### E-Commerce Sales Prediction and Marketing Decision Support System

Insightlytics is a data-driven decision support system developed to help
e-commerce businesses understand sales performance, forecast growth,
analyze business conditions, and create digital marketing strategies.

The application integrates machine learning, data analysis, model
interpretation, and interactive visualizations into a single platform.

------------------------------------------------------------------------

## Project Overview

The system uses approximately **65,543 e-commerce transaction records**
covering **2015--2025** across six product categories. The data is used
to develop prediction models and generate insights that support business
decision-making.

### Key Highlights

-   Sales growth prediction using **XGBoost Regression**.
-   Model optimization using **Randomized Search**.
-   Prediction interpretation using **SHAP** and **LIME**.
-   Historical sales trend analysis by year and product category.
-   Analysis of factors that support or constrain business growth.
-   Digital marketing strategy recommendations based on forecasting and
    model analysis.
-   Modular application architecture integrating React, FastAPI, and
    Streamlit.
-   Application services managed using **Docker Compose**.

------------------------------------------------------------------------

## Application Features

  -----------------------------------------------------------------------
  Feature                             Description
  ----------------------------------- -----------------------------------
  **Dashboard**                       Provides an overview of the
                                      e-commerce market, product
                                      categories, total transactions,
                                      total sales, and historical trends.

  **Sales Forecasting**               Estimates sales growth based on
                                      business inputs such as product
                                      category, average price, units
                                      sold, active products, rating, and
                                      promotion status.

  **Forecast Analysis**               Explains prediction results through
                                      factor contributions, business
                                      condition summaries, and supporting
                                      or constraining factors.

  **Market Analysis**                 Displays historical sales trends by
                                      product category, with year and
                                      category filters.

  **Digital Marketing                 Provides prioritized marketing
  Recommendations**                   strategies, analytical reasoning,
                                      marketing impact, and execution
                                      steps.

  **Model Interpretability**          Uses SHAP and LIME to help explain
                                      the factors influencing model
                                      predictions.
  -----------------------------------------------------------------------

------------------------------------------------------------------------


## Application Preview

### 1. Dashboard

The main page provides an overview of market performance, transaction volume, total sales, historical trends, and the contribution of each product category.

<p align="center">
  <img src="./image/Dashboard.png" alt="Insightlytics Dashboard" width="100%">
</p>

### 2. Sales Forecasting

Users can enter current business conditions to generate an estimated sales growth prediction for the following month.

<p align="center">
  <img src="./image/Forecasting.png" alt="Sales Forecasting Page" width="100%">
</p>

### 3. Forecast Analysis

Presents the forecast summary, trend direction, risk indication, and key factors influencing sales growth.

<p align="center">
  <img src="./image/Analisis_Forecast.png" alt="Forecast Analysis" width="100%">
</p>

The detailed analysis also presents supporting and constraining factors, business factor composition, and their impact on the prediction.

<p align="center">
  <img src="./image/Analisis_Forecast_Kondisi_Bisnis.png" alt="Business Condition Analysis" width="100%">
</p>

### 4. Market Analysis

Provides visualizations of historical sales trends by product category and year.

<p align="center">
  <img src="./image/Market.png" alt="Market Analysis" width="100%">
</p>

The chart includes hover interactions to display detailed sales values for the selected year and product categories.

<p align="center">
  <img src="./image/Hover_Market.png" alt="Market Chart Details" width="100%">
</p>

### 5. Digital Marketing Strategy Recommendations

Summarizes business insights and presents prioritized marketing strategy recommendations.

<p align="center">
  <img src="./image/Recommendation.png" alt="Digital Marketing Recommendations" width="100%">
</p>

Each recommendation includes its marketing impact, SHAP-based reasoning, execution steps, and a practical example.

<p align="center">
  <img src="./image/Strategi_Recommendation.png" alt="Recommendation Strategy Details" width="100%">
</p>

------------------------------------------------------------------------

## Technology Stack

### Frontend

-   React
-   TypeScript
-   Vite
-   Tailwind CSS

### Backend and API

-   Python
-   FastAPI

### Machine Learning and Data Analysis

-   Pandas
-   XGBoost
-   SHAP
-   LIME
-   Randomized Search

### Dashboard and Testing

-   Streamlit
-   Apache JMeter

### Containerization

-   Docker
-   Docker Compose

------------------------------------------------------------------------

## System Architecture

The application consists of three main services connected through the
internal Docker Compose network.

``` mermaid
flowchart TD
    U[User] --> FE[React Frontend<br/>Vite + TypeScript]
    FE --> API[FastAPI Backend]
    API --> ML[Prediction and Analysis<br/>XGBoost + SHAP + LIME]
    SD[Streamlit Dashboard] --> API
    API --> DATA[(Processed Data<br/>& Prediction Cache)]
```

  -------------------------------------------------------------------------
  Service                 Responsibility          Local URL
  ----------------------- ----------------------- -------------------------
  Frontend                Main application        `http://localhost:5173`
                          interface               

  Backend                 API and prediction      `http://localhost:8000`
                          services                

  Streamlit Dashboard     Supporting analytics    `http://localhost:8501`
                          dashboard               
  -------------------------------------------------------------------------

------------------------------------------------------------------------

## Installation and Setup

Insightlytics can be run in two ways:

1.  **Using Docker Compose** --- the recommended approach for running
    all services together.
2.  **Running locally** --- suitable for development and code changes.

### A. Installation with Docker Compose (Recommended)

#### Prerequisites

Make sure the following tools are installed:

-   [Docker Desktop](https://www.docker.com/products/docker-desktop/)
-   [Git](https://git-scm.com/)
-   An internet connection to download images and dependencies during
    the build process.

On Windows, open Docker Desktop and make sure the Docker Engine status
is **Running** before executing the commands.

#### 1. Clone the repository

Open a terminal and run:

``` bash
git clone https://github.com/febbyjwh/InsightLystics.git
cd <YOUR_PROJECT_FOLDER>
```

Replace `<YOUR_REPOSITORY_URL>` with your GitHub repository URL and
`<YOUR_PROJECT_FOLDER>` with the cloned project folder name.

#### 2. Validate the Docker Compose configuration

Make sure `compose.yaml` is located in the project root, then run:

``` bash
docker compose config
```

This command validates the service configuration before starting the
application.

#### 3. Build and start all services

``` bash
docker compose up --build -d
```

Docker Compose will build the images and start the following three
services:

-   **backend** --- the API service powered by FastAPI.
-   **dashboard** --- the analytics dashboard powered by Streamlit.
-   **frontend** --- the application interface powered by React.

The first build may take longer because Docker needs to download base
images and install dependencies.

#### 4. Check container status

``` bash
docker compose ps
```

Make sure all three services are running. The backend has a health
check; the dashboard and frontend wait until the backend is healthy
before starting.

#### 5. Access the application

Once the containers are running, open these URLs in your browser:

  Service               URL
  --------------------- -------------------------
  React Frontend        <http://localhost:5173>
  FastAPI Backend       <http://localhost:8000>
  Streamlit Dashboard   <http://localhost:8501>

#### 6. View application logs

To view logs from all services:

``` bash
docker compose logs -f
```

To view logs from a specific service:

``` bash
docker compose logs -f backend
docker compose logs -f dashboard
docker compose logs -f frontend
```

#### 7. Stop the application

``` bash
docker compose down
```

This command stops and removes the containers and network created by
Compose. Data stored in named volumes is preserved.

To start the application again:

``` bash
docker compose up -d
```

If code or configuration changes need to be rebuilt:

``` bash
docker compose up --build -d
```

> **Note:** Run Docker Compose commands from the project root directory,
> where `compose.yaml` is located. You do not need to click the Play
> button for each container in Docker Desktop when all services have
> already been started with `docker compose up`.

### B. Local Installation (Without Docker)

This approach runs each service separately and is suitable for
development.

#### Prerequisites

-   Python 3.12
-   Node.js 22
-   pnpm 12.8.1
-   Git

#### 1. Clone the repository

``` bash
git clone <YOUR_REPOSITORY_URL>
cd <YOUR_PROJECT_FOLDER>
```

#### 2. Set up the Python environment

Run these commands from the project root:

``` powershell
py -3.12 -m venv venv312
.\venv312\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks the environment activation script, run the
following command in the current PowerShell session:

``` powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again:

``` powershell
.\venv312\Scripts\Activate.ps1
```

#### 3. Start the FastAPI backend

Open the first terminal from the project root:

``` powershell
.\venv312\Scripts\Activate.ps1
cd MarketApi
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

The backend will be available at `http://127.0.0.1:8000`.

#### 4. Start the React frontend

Open a second terminal from the project root:

``` powershell
corepack enable
corepack prepare pnpm@12.8.1 --activate
pnpm install --frozen-lockfile
$env:INSIGHTLYTICS_API_TARGET = "http://127.0.0.1:8000"
pnpm dev
```

The frontend will run at the local address displayed by Vite, usually
`http://localhost:5173`.

#### 5. Start the Streamlit dashboard

Open a third terminal from the project root:

``` powershell
.\venv312\Scripts\Activate.ps1
streamlit run InsightLystics.py
```

The Streamlit dashboard is usually available at `http://localhost:8501`.

> **Note:** When running locally, the backend, frontend, and Streamlit
> dashboard must each run in a separate terminal. Keep all three
> terminals active while using the application.

### Troubleshooting

  -----------------------------------------------------------------------
  Issue                               Suggested Solution
  ----------------------------------- -----------------------------------
  Docker Engine is not running        Open Docker Desktop and wait until
                                      the Engine status shows Running.

  Port 5173, 8000, or 8501 is already Stop the other application using
  in use                              the port, then restart the service.

  Frontend cannot connect to the API  Make sure the backend is running
                                      and the API URL matches the
                                      selected running mode (Docker or
                                      local).

  Backend is not healthy              Check the logs using
                                      `docker compose logs -f backend`.

  Code changes are not reflected in   Rebuild the services using
  Docker                              `docker compose up --build -d`.

  Python installation fails           Make sure Python 3.12 is installed
                                      and the virtual environment is
                                      active.
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## Machine Learning Workflow

The machine learning development process consists of the following
stages:

1.  **Data Preparation** --- cleaning, preprocessing, and transforming
    the e-commerce data.
2.  **Feature Engineering** --- preparing relevant business features for
    model development.
3.  **Feature Selection** --- selecting the features used by the
    prediction model.
4.  **Model Development** --- training an XGBoost regression model.
5.  **Hyperparameter Optimization** --- applying Randomized Search to
    find suitable model configurations.
6.  **Model Interpretation** --- using SHAP and LIME to understand the
    factors influencing predictions.
7.  **Application Integration** --- connecting prediction and analysis
    capabilities to the application through the backend API.

------------------------------------------------------------------------

## Performance Testing

API performance testing was conducted using **Apache JMeter** to
evaluate backend responses under simulated request loads.

------------------------------------------------------------------------

## Project Scope

Insightlytics is developed as a portfolio project to demonstrate the
integration of:

-   Machine learning for business forecasting;
-   Data analysis and model interpretability;
-   Full-stack web application development;
-   REST API integration; and
-   Multi-service application deployment using containers.

------------------------------------------------------------------------

## About the Developer

**Febby Juwita Hizriani**

-   GitHub: [@febbyjwh](https://github.com/febbyjwh)
-   LinkedIn: [Febby
    Hizriani](https://www.linkedin.com/in/febby-hizriani-a14073245/)

------------------------------------------------------------------------

```{=html}
<p align="center">
```
`<i>`{=html}Turning e-commerce data into actionable insights for better
business decisions.`</i>`{=html}
```{=html}
</p>
```
