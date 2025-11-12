import requests
import os
import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

client = OpenAI(api_key=OPENAI_API_KEY)


careers_list = []

with open('../data/careers_list.json') as json_data:
  careers_list = json.load(json_data)
  
business_list = [job for job in careers_list if job['category'] == 'Business & Management']


  
def create_career_path(jobs_list : list):
  
  count = 1
  
  results_list = []
  career_schema = "class Career(BaseModel): title:str description:str required_skills:list education: list industries: list avg_salary : Optional[float] demand_level:str job_keywords : list sample_jobs : list recommended_courses:list"
  
  for item in jobs_list:
    job = item['job']
    category = item['category']
    
    input_text = input_text = f"""
    You are a career planning expert.
    Return ONLY valid JSON (no markdown, no explanations, no backticks).
    Respond only with valid JSON. Do not include markdown, explanations, or any text outside the JSON object.
    Avg salary based in USD
    Output must strictly follow this schema:

    {career_schema}

    Generate a JSON object for the job "{job}" in the category "{category}".
    """
    response = client.responses.create(
          model="gpt-4.1-nano", 
          input=input_text,
          max_output_tokens=300
      )
    
    try:
        parsed_json = json.loads(response.output_text)
        results_list.append(parsed_json)
        print(f"✅ Job {count} ({job}) created")
    except json.JSONDecodeError:
        print(f"⚠️ Skipped job {count} ({job}) – invalid JSON")
        with open("failed_jobs.txt", "a") as fail_log:
            fail_log.write(f"{count} | {job}\n")
        continue
    count += 1
    
  with open('../data/career_paths.json', 'w', encoding='utf-8') as f:
    json.dump(results_list, f , indent=4, ensure_ascii=False)
  return results_list


if __name__ == "__main__":
  career_paths = create_career_path(careers_list)