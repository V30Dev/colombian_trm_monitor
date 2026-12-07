import requests

response = requests.get('https://www.datos.gov.co/resource/32sa-8pi3.json')
print(response.status_code)

data = response.json()
print(len(data))
print(f"- {data[0]}")