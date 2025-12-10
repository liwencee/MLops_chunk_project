# data_pipeline/flow.py
from prefect import flow, task
from ingest import load_raw, preprocess, save_processed

@task
def t_load():
    return load_raw()

@task
def t_pre(df):
    return preprocess(df)

@task
def t_save(df):
    save_processed(df)
    return True

@flow(name="etl-flow")
def etl_flow():
    df = t_load()
    df2 = t_pre(df)
    t_save(df2)

if __name__ == "__main__":
    etl_flow()
