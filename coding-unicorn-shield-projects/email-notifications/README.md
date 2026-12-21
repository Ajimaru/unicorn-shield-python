# Coding Unicorn Shield Project: Personal Email Notifications

Emails are one of the dinosaurs of commnication methods. It's older than the World Wide Web and are still used by many people today. We use it in the Coding World office on a daily basis. So why not visualise with how many unread emails you have and what better to use than a cute unicorn! Here we have some example on how it looks in reality:

![Coding Unicorn Shield Project Personal EMail Notificaitons](img/email-notifications-example-shield.gif)

## Basics

Even though that email is quiet old it is still used a lot. One reason is that everyone can just install a email server and start sending their own emails. Another reason for this is, that their are open protocolls for managing your emails. One of them is called [IMAP](https://en.wikipedia.org/wiki/Internet_Message_Access_Protocol). This protocolls enables multiple email clients (like your web mail, [thunderbird](https://www.mozilla.org/en-US/thunderbird/) or apps ) to manage your emails at the same time. Because this protocoll is open and so standarized we can easily integrate it into our python or other programming projects.The necassary libaries are already installed on your pi.

## What you need

1. Running Raspberry Pi with an Internet connection
2. An E-Mail account + Credentials (email, password and maybe the server)
3. Your Coding Unicorn Shield

## The Code

[**email-notifications.py**](email-notifications.py)

```python
import imaplib
import os
import time

import unicornshield as unicorn

MAIL_SERVER = 'server'
MAIL_USERNAME = 'name@email.com'
MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', '')

mail = None


def connect():
    global mail

    unicorn.setAll(155, 155, 155)
    unicorn.show()
    mail = imaplib.IMAP4_SSL(MAIL_SERVER)
    mail.login(MAIL_USERNAME, MAIL_PASSWORD)
    mail.list()
    mail.select("inbox")
    unicorn.clear()


connect()


def get_unread_mails():
    data = mail.search(None, 'UNSEEN')
    count = len(str(data[1]).split())
    if str(data[1]) == "['']":
        count = 0
    return int(count)


do_not_disturb = False
last_checked = time.time()
WAIT_TILL_NEXT_CHECK = 60*2
unread_mails = get_unread_mails()

while True:
    if time.time() > last_checked + WAIT_TILL_NEXT_CHECK:
        try:
            unread_mails = get_unread_mails()
        except (imaplib.IMAP4.error, OSError):
            connect()
            unread_mails = get_unread_mails()
        last_checked = time.time()

    if unicorn.buttonPressed():
        do_not_disturb = not do_not_disturb

    unicorn.clear()
    if do_not_disturb:
        unicorn.setPixel(0, 0, 0, 155)
        unicorn.show()
    else:
        if 1 <= unread_mails <= 9:
            for x in range(unread_mails):
                unicorn.setPixel(x, 0, 155, 0)
        elif unread_mails > 9:
            unicorn.setAll(155, 0, 0)
        else:
            unicorn.setPixel(0, 150, 150, 0)
        unicorn.show()
```

## Step for Step

Because the code is very long we won't got for everything into detail. You find more information in the [Demo and Documentation Project](../demo+documentation).

In the first five lines we are importing all the necassary libaries. We need the `imaplib` for the communication with the email server.

In line 7 to 9 we defining the variables for the email server settings. *MAIL_SERVER* is for the adress of the mail server (e.g.: imap.googlemail.com), the second is *MAIL_USERNAME* this is usually your email adress and *MAIL_PASSWORD* for your email password. The password is read from the environment variable `MAIL_PASSWORD`, so it never ends up in the code: start the program with `export MAIL_PASSWORD=...` followed by `python3 email-notifications.py`. Please keep in mind that you should never publish this information publicly.

In the next step we are creating an empty variable with the name *mail* we need this in the later use.

In line 14 we are creating our function and are calling it `connect()`. In this function we will handle the connection process to the email server. For this we first need make the variable *mail* accessiable in the function. In the next step we turning all the Pixels/RGB LEDs white in line 17 and 18 so the user knows, what is going on.
In the lines 19 to 22, we are creating the email connection with the credentials we have created before and opening the inbox. This is main folder and the folder you normally see your new emails. In the end of the funciton we are turning the Pixels on the Unicorn Shield off.

In line 26 we are calling this function for the first time. Keep in mind that this function will then change the *mail* variable which we can use later.

In the line 29 we are creating a second function. It is called `get_unread_mails()`. This function is, like the name suggest, to get a number of how many unread emails are in the inbox. For this we are creating in line 30 the variable *data* and are saving in it the results of `mail.search(None, 'UNSEEN')`. With this function we can server our inbox for unseen emails. In the next step we only need to get the amount of unread emails. Unforunatily we need to some tricks in line 31. All we are doing is converting the result and then count it with the `len()` function. Unless their are no emails, we have now the amount of unseen emails saved in the variable *count*. In line 32 and 33 we are checking for the possibilites that their are no unseen emails in the inbox. In line 34 we are returning the number of emails.

In line 37 to 40 we are defining some variable that will important in the next step. Here we are also calling for the first time the `get_unread_mails()` function.

In line 42 our main program starts with a while loop that is always running.

In line 43 we have an if statements that checks if it is time again to check the emails. You don't want todo that too often because a) it's normally not changing so often b) you don't want to give your email servers too many requests. You can vary this waiting time with changing the variable *WAIT_TILL_NEXT_CHECK* in line 39. The wait time is saved in seconds.
If it is time for checking again, the code intended from line 44 to 49 are executed. Here we have a try statement. This statement is checking if the `get_unread_mails()` is able to perform it's job. If we use this problem longer, it can happen that the connection breaks. In this case we are creating the connection again in line 47 and getting the amount of unread emails in line 48.
Either way, we are saving in the variable *last_checked* the last time we have checked.

In the next part from line 51 to 52 we are checking if their is any change for the do not disturb function. We are checking this by getting  the status of the button with the function `.buttonPressed()`. If the button is pressed the status chould change. Luckily their are only two possibilites. Either the Variable *do_not_disturb* is `True` so disturbins or it is `False`.

The part from line 54 to 66 is the last part. In this part we are creating the visulation for the emails.
For this we are usinng multiple if statements.
In the first if stement beginning in 55 we are checking if the `do_not_disturb` is on. In this case we don't want to show any information. For this we simply color the first Pixel in blue in line 56 and 57. This looks like this on the shield:

![Activated Do Not Disturb Mode Coding Unicorn Shield](img/do-not-disturb.jpg)

In the else statement we are than handeling the email visualisations.

In 59 we are checking in the if statements that the variable *unread_mails* is less or equal than 9 and more equal than 1. If this is the case, the for loop in line 60 and 61 is activated. With the help of this for loop we display so many Pixels in the green color as their are unread emails.Here is an example for 7 unread emails:

![7 Unread emails Coding Unicorn Shield](img/7-emails-shield.jpg)

Now we only have two possible cases left. In line 62 we are checking if their are more than 9 unread emails. In this case, we can't display the amount of emails correctly but we can just make all pixels glowing in the red color. This is maye also a good motivation to finally check on those unread emails.

![11 Unread emails Coding Unicorn Shield](img/11-emails-shield.jpg)

The only other case is checked in line 64 and 65. If we don't have any unread emails we also want to display that. For this we are using just the color yellow on the first pixel.

![0 Unread emails Coding Unicorn Shield](img/0-emails-shield.jpg)

Because we don't want to write `show()` for every possible ways and so only copy and paste, we used it once on the end.

## Conclusion

A) Emails are great and a good examples why open systems can be an awesome playground! You couldn't have done this easiy for facebook messanges or snaps.
B) The Coding Unicorn Shield is a great addon for such Projects! You can use the LEDs for creating awesome animations and the input devices for interactions.
