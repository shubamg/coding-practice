
# Import the following modules
from datetime import datetime

from pywebio.input import *
from pywebio.output import *
from pywebio.session import *
import pushbullet as pushbulletpkg
import time

TIME_ZONE_STR = '%a, %d %b %Y %H:%M:%S %Z'
x = datetime.strptime('Mon, 09 May 2022 09:51:21 IST', TIME_ZONE_STR)
print(x)
# Get the access token from Pushbullet.com
access_token = "o.8enVtJ8IyE0xkuBpllar7m78f0Do9jjd"

# Taking input from the user
# data = input('Title')
#
# # Taking large text input from the user
# text = textarea(
#     "Text", rows=3, placeholder="Write something...",
#     required=True)

# Get the instance using access token
pb = pushbulletpkg.Pushbullet(access_token)

# Send the data by passing the main title
# and text to be send
push = pb.push_note("alpha", "beta")

# Put a success message after sending
# the notification
put_success("Message sent successfully...")

# Sleep for 3 seconds
time.sleep(3)

# Clear the screen
clear()

# Give the pop at last
toast("Thanks for using it :)")

# hold the session until the whole work finishes
hold()