from datetime import datetime, timedelta



# instead of taking data from db fetch data from api
# as the status of the builds can change  due to flaky issues
def fetch_fresh_data_from_api_for_last_n_days(n_days=3):
    today = datetime.today()
    n_days_prev = today - timedelta(days=n_days + 1)
    print(n_days_prev)



fetch_fresh_data_from_api_for_last_n_days()