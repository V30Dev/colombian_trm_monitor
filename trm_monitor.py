import requests
from datetime import date

TRM_API_URL = 'https://www.datos.gov.co/resource/32sa-8pi3.json'


def get_trm(target_date):
    date_str = target_date.isoformat()
    params = {'$where': f"vigenciadesde <= '{date_str}' AND vigenciahasta >= '{date_str}'"}
    response = requests.get(TRM_API_URL, params=params)

    record = response.json()[0]
    record['valor'] = float(record['valor'])
    
    return record


def main():
    today = date.today()
    trm = get_trm(today)
    print(trm)


if __name__ == '__main__':
    main()