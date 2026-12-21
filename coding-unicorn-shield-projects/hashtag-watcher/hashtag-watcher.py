import os
import time

import unicornshield as unicorn
from twython import TwythonStreamer

SEARCH_TERM = '#WednesdayWisdom'

# API credentials are read from the environment, never hard-coded:
#   export TWITTER_APP_KEY=... TWITTER_APP_SECRET=...
#   export TWITTER_OAUTH_TOKEN=... TWITTER_OAUTH_TOKEN_SECRET=...
APP_KEY = os.environ.get('TWITTER_APP_KEY', '')
APP_SECRET = os.environ.get('TWITTER_APP_SECRET', '')
OAUTH_TOKEN = os.environ.get('TWITTER_OAUTH_TOKEN', '')
OAUTH_TOKEN_SECRET = os.environ.get('TWITTER_OAUTH_TOKEN_SECRET', '')


# Setup callbacks from Twython Streamer
class BlinkyStreamer(TwythonStreamer):
  def on_success(self, data):
    if 'text' in data:
      print(data['text'])
      print()
      unicorn.setAll(155,0,155)
      unicorn.show()
      time.sleep(1)
      unicorn.clear()


# Create streamer
try:
  stream = BlinkyStreamer(APP_KEY, APP_SECRET, OAUTH_TOKEN, OAUTH_TOKEN_SECRET)
  stream.statuses.filter(track=SEARCH_TERM)
except KeyboardInterrupt:
  unicorn.clear()
