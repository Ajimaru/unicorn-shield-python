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
