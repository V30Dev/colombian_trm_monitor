import os
import argparse
from datetime import date, datetime

import requests
from dotenv import load_dotenv

TRM_API_URL = 'https://www.datos.gov.co/resource/32sa-8pi3.json'


def http_error_message(status):
	if status == 403:
		return 'ERROR: Access denied. Check SOCRATA_APP_TOKEN in your .env file'
	elif status == 429:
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


def get_trm(target_date, api_token=None):
	date_str = target_date.isoformat()
	params = {'$where': f"vigenciadesde <= '{date_str}' AND vigenciahasta >= '{date_str}'"}
	headers = {}

	if api_token:
		headers['X-App-Token'] = api_token
		
	response = requests.get(TRM_API_URL, params=params, headers=headers, timeout=10)
	response.raise_for_status()

	data = response.json()

	if not data:
		raise ValueError(f"No TRM published for {date_str}")

	record = data[0]
	record['valor'] = float(record['valor'])
	record['vigenciadesde'] = datetime.fromisoformat(record['vigenciadesde']).date()
	record['vigenciahasta'] = datetime.fromisoformat(record['vigenciahasta']).date()

	return record
	

def usd_to_cop(usd, trm_value):
	return trm_value*usd


def get_alert_threshold():
	raw = os.getenv('TRM_ALERT_THRESHOLD')

	if not raw:
		return None

	try:
		threshold = float(raw)
		return threshold
	except ValueError:
		raise ValueError(f"Invalid TRM_ALERT_THRESHOLD: '{raw}' is not a number")	


def main():
	parser = argparse.ArgumentParser(description="Gets today's colombian TRM and optionally converts USD to COP")
	parser.add_argument('--usd', type=float, help='Value in USD')
	args = parser.parse_args()

	has_usd = args.usd is not None

	if has_usd and args.usd <= 0:
		parser.error(message='--usd must be a positive amount')

	load_dotenv()
	try:
		threshold = get_alert_threshold()
	except ValueError as error:
		print(f"⚠️  {error}")
		return

	today = date.today()
	api_token = os.getenv('SOCRATA_APP_TOKEN')

	try:
		trm_record = get_trm(today, api_token=api_token)
		
		if threshold is not None and trm_record['valor'] > threshold:
			print(f"⚠️  Alert: TRM is above ${to_colombian_value(threshold)}⚠️")

		print(format_trm(trm_record))

		if has_usd:
			usd_value = args.usd
			cop_value = usd_to_cop(usd_value, trm_record['valor'])
			print(f"USD ${usd_value:,.2f} = COP ${to_colombian_value(cop_value)}")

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