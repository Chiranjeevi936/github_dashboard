###
### BACKEND USING FASTAPI
###


from fastapi import FastAPI
import os
import requests
from datetime import datetime
from dotenv import load_dotenv
from pymongo import MongoClient
load_dotenv('../.env')
app = FastAPI()


GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")
DB_NAME = 'test'

GITHUB_API_URL = 'https://api.github.com'
headers={ "Authorization" :f"Bearer {GITHUB_TOKEN}" }

client = MongoClient("mongodb://cap:panda@localhost:27017/?authSource=admin")
db = client[DB_NAME]

def cli_log(log:str):
    print(f"[DEBUG]: {log}")

def write_log(log, data_type='json'):
    import json
    filename = 'log.json'
    try:
        with open(filename, 'w') as fp:
            json.dump(serialize_db_data(log), fp, indent=4)
    except Exception as ex:
        print(f"failed to write the log: {ex}")

def serialize_db_data(data: list|dict):
    cli_log(f"serializing the data: {type(data)}")
    if isinstance(data, list):
        items = []
        for item in data:
            if "_id" in item:
                item["_id"] = str(item["_id"])
                items.append(item)
        return items if items else data
    if isinstance(data, dict):
        if "_id" in data:
            data['_id'] = str(data['_id'])
        return data
    
    return data


def insert_db(data:dict | list = None,  table:str = 'runs'):
    collection = db[table]

    def insert_one_if_not_already_exist(row):
        if collection.find_one({"id":row["id"]}):
            cli_log(f"found run with id in {table} table: {row['id']}")
        else:
            cli_log(f"new run {row['id']}.inserting to db table {table}")
            print("######## ") if str(row['id']) == '24619791890' else print("$$$$$$")
            collection.insert_one(row)

    if isinstance(data, dict):
        insert_one_if_not_already_exist(data)

    if isinstance(data, list):
        for row in data:
            insert_one_if_not_already_exist(row)


@app.get("/")
def root():
    response = requests.get(f"{GITHUB_API_URL}/repos/ROCm/TheRock/actions/workflows", )
    data = response.json()
    print(f"response code: {response.status_code}")
    return serialize_db_data(data)

@app.get("/runs/{workflow_id}")
def runs(workflow_id):
    response = requests.get(f"{GITHUB_API_URL}/repos/ROCm/TheRock/actions/workflows/{workflow_id}/runs?branch=main&event=schedule", )
    data = response.json()
    print(f"response code: {response.status_code}")
    runs_data = data['workflow_runs']
    if response.status_code == 200:
        insert_db(runs_data)
        # write_log(runs_data)
        # for run in runs_data:
            # jobs(run['id'])
    return serialize_db_data(runs_data)


@app.get('/jobs/{run_id}')
def jobs(run_id):
    '''
    fetch the jobs of a run
    '''
    response = requests.get(f'{GITHUB_API_URL}/repos/ROCm/TheRock/actions/runs/{run_id}/jobs', headers=headers)
    if response.status_code == 200:
        jobs_data = response.json()['jobs']
        insert_db(jobs_data, table='jobs')
        return serialize_db_data(jobs_data)
    else:
        print(response.text)
        return {"FAILED":f"failed to get data: {response.status_code}"}
    

@app.get('/refresh')
def refresh_latest_entries():pass


    
# instead of taking data from db fetch data from api
# as the status of the builds can change  due to flaky issues
def fetch_fresh_data_from_api_for_last_n_days(n_days=3):
    today = datetime.today()

## utility functions - no need run along with server
def add_all_jobs():
    collection_runs = db['runs']
    runs = collection_runs.find({})
    for run in runs:
        jobs(run['id'])
        

# add_all_jobs()