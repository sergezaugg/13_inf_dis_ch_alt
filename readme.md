# Swiss Infectious Disease Explorer

[![Python package tests](https://github.com/sergezaugg/13_inf_dis_ch_alt/actions/workflows/streamlit_smoke_test.yml/badge.svg)](https://github.com/sergezaugg/13_inf_dis_ch_alt/actions/workflows/streamlit_smoke_test.yml)
![Python](https://img.shields.io/badge/python-3.12-blue)
[![GitHub tag](https://img.shields.io/github/v/tag/sergezaugg/13_inf_dis_ch_alt)](https://github.com/sergezaugg/13_inf_dis_ch_alt/tags)
![License](https://img.shields.io/badge/license-MIT-green)
[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://swiss-inf-dis-explorer.streamlit.app/)


### Features
- Visualizes weekly, monthly, and yearly incidence of infectious diseases in Switzerland
- Select custom disease subset to compare
- Simple moving-window-based estimation of trends 
- Data automatically downloaded via the official FOPH API

### Dependencies (Python packages)
Streamlit ◆ [swidis_dataprep](https://github.com/sergezaugg/13_swidis_data_service)

### Dependencies (Data sources)
[FOPH Infectious Disease Data API](https://www.idd.bag.admin.ch/en/portal-data).

### Installation
1. Clone the repository  
2. Create and activate a Python venv
3. Install dependencies with ```pip install -r requirements.txt```

### Set maintenance code via secret (for streamlit.io deployment)
1. Create a file ```.streamlit/secrets.toml``` with one key: ```maintenancecode```
2. The value is a string with you code.
3. This is needed to access the data refresh button in running app

### Usage (Easy with VS Code)
1. Open this repo with "Open Folder..."
2. Activate virtual environment (CTRL-SHIFT-P, "Python Select Interpreter") 
3. In terminal: ```streamlit run app.py```

### Set maintenance code via env variable 
```
set MAINTENANCE_CODE=1234
streamlit run app.py
```



### custom start with env variables
```
set SWIDIS_API_URL=https://api.idd.bag.admin.ch/api/v1
set DEPLOY_MODE=direct
streamlit run app.py
```

### custom start in data-service mode
This mode is for docker compose and kubernetes deployments, see [repo](https://github.com/sergezaugg/13_swidis_deployment)  
DEPLOY_MODE=data-service tells app to take data from a volume 
```
set DEPLOY_MODE=data-service
streamlit run app.py
```

### Usage (With CMD terminal under windows)
1. Open cmd and navigate to root dir of this repo
3. Activate venv with ```[full-path-to-venv-dir]\Scripts\activate.bat```
4. type: ```streamlit run app.py```

### Credits
- Data management and curation: [Swiss Federal Office of Public Health (FOPH)](https://www.bag.admin.ch/)
- Web-app concept, analytics and implementation by Serge Zaugg ([Pollito-ML](https://github.com/sergezaugg))

### License
[MIT License - © 2026 Serge Zaugg](LICENSE)





