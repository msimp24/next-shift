import os
from dotenv import load_dotenv
import json
import requests
import pandas as pd
from dateutil import parser

load_dotenv()

APP_ID = os.getenv('ADZUNA_APP_ID')
API_KEY = os.getenv('ADZUNA_API_KEY')

def get_job_data():
  url = f"https://api.adzuna.com/v1/api/jobs/ca/search/1?app_id={APP_ID}&app_key={API_KEY}&content-type=application/json"
  
  try:
    
    data = requests.get(url)
  
    jobs = data.json()
    
    jobs = jobs['results']
    
    records = []
    for job in jobs:
      created_str = job.get('created')
      created_dt = parser.isoparse(created_str)
      record = {
        'id': job.get('id'),
        'title': job.get('title'),
        'company_name': job.get('company', {}).get('display_name'),
        'description': job.get('description'),
        'location': job.get('location', {}).get('display_name'),
        'category_label': job.get('category', {}).get('label'),
        'salary_min': job.get('salary_min'),
        'salary_max': job.get('salary_max'),
        'salary_is_predicted': job.get('salary_is_predicted') == '1',
        'contract_type': job.get('contract_type'),
        'contract_time': job.get('contract_time'),
        'created': created_dt,
        'redirect_url': job.get('redirect_url')
      }
      records.append(record)

    df = pd.DataFrame(records)
    
    print(df)
    
      
    
  except Exception as e:
    print(f"Error getting data from adzuna: {e}")  
    
    
  
if __name__ == "__main__":
  get_job_data()