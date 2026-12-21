# Coding Unicorn Shield Project: Hashtag Watch

Twitter is a great service for short messages with less than 140 characters. You can follow for example us at [@codingworlden](https://twitter.com/codingworlden) but you also can integrate it easily in your program because of their quiet open API. In this project, we are using their API and are listening to special words which are send. You can easily mark a tweet with a # or hashtag for a topic. With this project we are listening to one hashtag and every time someone is using this hashtag, our Coding Unicorn Shield will blink. In this example we are have listned to [#WednesdayWisdom](https://twitter.com/search?q=%23WednesdayWisdom) but obviously you can look for various content. You can find more information in this [Sparkfun Tutorial](https://learn.sparkfun.com/tutorials/raspberry-pi-twitter-monitor) and this [Tutorial by the Raspberry Pi Foundation](https://www.raspberrypi.org/learning/getting-started-with-the-twitter-api/worksheet/)

![Unicorn Shield blinking for #WednesdayWisdom tweets](img/hashtag-watcher-wednesWisdom.gif)

## What you need

For this you need:

1. A running Rasbpberry Pi with an Internet Connection
2. Your Coding Unicorn Shield
3. Twitter Account and APP Credentials ([Click here for a tutorial](create-twitter-api-account.md))

## Needed libraries

For this project to work we need to install the following python libaries on your raspberry pi:

`sudo pip3 install twython`

 In our case we did also need to install the following libary:

 `sudo pip3 install requests requests_oauthlib`

## Code

[**hashtag-watcher.py**](hashtag-watcher.py)

```python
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
```

```bash
export TWITTER_APP_KEY=... TWITTER_APP_SECRET=...
export TWITTER_OAUTH_TOKEN=... TWITTER_OAUTH_TOKEN_SECRET=...
sudo -E python3 hashtag-watcher.py
```

Before starting the program, export your API credentials as environment variables (see above); the program reads them in line 12 to 15. Please keep in mind to never publish them.

## Step for step

In first five lines we are importing all the libaries. `os` is used to read the API credentials from the environment. We need the `unicornshield` for talking to RGB LEDs on the Unicorn. The `twython` libary is our favorite libary for dealing with the Twitter API. This makes the work really easy like you will see in the program.

In line 7 we defining the variable *SEARCH_TERM* and are filling it with a string and in this string we having our hashtg. You can change this to the hashtag of your choice.

In line 9 to 15 we creating variables for the API credentials. They are read from environment variables, so the credentials never end up in the code.

The next part is a bit complicated so we will try to give a short but easy conclusion. We are basically creating a new class which is based on the TwythonStreamer class which is part of the Twython libary. A class creates a lot of possible ways to structure your program. We don't need to know so much about the TwythonStreamer class because the only interesting thing for us is the on_success() function. This function is only called, then the search term is found. So every in intened in line 22 to 27 is only executed then the search term is found. In this case we are first of all printing the tweet in line 22 and 23. You don't need this two lines for the blinking unicorn. In line 24 to 27 we are doing the blinking magick. For this we are using the `.setAll()` function with which we can set all the RGB LEDs to one color. In this case we choose purple.
In line 27 we are turning all LEDs off. In line 26 you can change the time of blinking. If you don't have so many hashtags you also can use a longer time of blinking.

We have created now the class, but we didn't implement it. This is hapening in line 31 to 35. We are first of all creating the variable *stream* and filling it with the class BlinkyStreamer. This class uses as parameters the API credentials. You probaly cann already see the connection to the class we created in line 19. With the comand in line 33 we are making sure that the function which we created in line 20 is called if their is the SEARCH_TERM we are looking for.
All this is wrapped in a try statement and the program can be closes with `Ctrl + C`

## Conclusion

With this project we can easily visulize the global buzz of social media. We can use this for our own hastags or for displaying hashtags at an event. This is also cool because everyone with a twitter account can make the unicorn blinkg. But it also shows what things we can display with the Coding Unicorn Shield.

Code - Create - Change
