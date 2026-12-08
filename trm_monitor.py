import requests
from datetime import date, datetime

TRM_API_URL = 'https://www.datos.gov.co/resource/32sa-8pi3.json'



def http_error_message(status):
	if status == 429:
		return 'ERROR: Too many requests, please stand by'
	elif 400 <= status < 500:
		return 'ERROR: App has an issue, contact support'
	elif 500 <= status < 600:
		return 'ERROR: Service is not available, try later'
	else:
		return 'ERROR: Unhandled error'



def to_colombian_value(value):
	us_format = f"{value:,.2f}"
	swap = str.maketrans(',.','.,')
	return us_format.translate(swap)



def format_trm(record):
	from_date = record['vigenciadesde'].strftime('%d/%m/%Y')
	to_date = record['vigenciahasta'].strftime('%d/%m/%Y')
	colombian_value = to_colombian_value(record['valor'])

	return f"TRM: ${colombian_value} {record['unidad']} · valid from {from_date} to {to_date}"



def get_trm(target_date):
	date_str = target_date.isoformat()
	params = {'$where': f"vigenciadesde <= '{date_str}' AND vigenciahasta >= '{date_str}'"}
	
	response = requests.get(TRM_API_URL, params=params, timeout=10)
	response.raise_for_status()
	data = response.json()

	if not data:
		raise ValueError(f"No TRM published for {date_str}")

	record = data[0]
	record['valor'] = float(record['valor'])
	record['vigenciadesde'] = datetime.fromisoformat(record['vigenciadesde']).date()
	record['vigenciahasta'] = datetime.fromisoformat(record['vigenciahasta']).date()

	return record
	


def main():
	today = date.today()

	try:
		trm = get_trm(today)
		print(format_trm(trm))
	except ValueError as error:
		print(error)
	except requests.exceptions.ConnectionError:
		print('ERROR: Connection Error, please check you are online')
	except requests.exceptions.Timeout:
		print('ERROR: The request took more time than expected, try again')
	except requests.exceptions.HTTPError as error:
		status = error.response.status_code
		print(http_error_message(status))
	except requests.exceptions.RequestException:
		print('ERROR: unhandled error')



if __name__ == '__main__':
	main()