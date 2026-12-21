from secrets import randbelow
from time import sleep

import requests
import unicornshield as unicorn

url = "http://api.open-notify.org/astros.json"  # HTTP-only API, public data

def displayPoepleInSpace():
  unicorn.clear()
  for i in range(9):
    unicorn.setPixel(i, randbelow(256), randbelow(256), randbelow(256))
    unicorn.show()
    sleep(0.3)
  r = requests.get(url, timeout=10)  # nosemgrep
  j = r.json()
  n = j['number']
  unicorn.clear()
  for i in range(n):
    unicorn.setPixel(i, 0,0,255)
    unicorn.show()


displayPoepleInSpace()

try:
  while True:
    if unicorn.nose() > 0.2:
      displayPoepleInSpace()
except KeyboardInterrupt:
  unicorn.clear()
