import os
import json

with open('../data/career_paths.json', "r") as f:
  careers_list = json.load(f)
  
print(careers_list)


    