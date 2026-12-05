import pytz
from telethon import events
from telethon.sync import TelegramClient

# from visa.asyncio_local import schedule_asyncio_periodically
# from visa.check_your_visa_slots import get_slot_info
from asyncio_local import schedule_asyncio_periodically
from check_your_visa_slots import get_slot_info

CHECK_YOUR_VISA_SLOTS_DELAY_SECS = 600

APP_NAME = 'amolVisaHelper'
API_ID = 18487309
API_HASH = '477174ae93a8ca3b5d3160773eebe4fe'
IST_TIME_ZONE = pytz.timezone('Asia/Kolkata')
US_TIME_ZONE = pytz.timezone('America/Los_Angeles')
AMOL_CONTACT_NUMBER = '+918958787665'
SHUBHAM_CONTACT_NUMBER = '+14083292067'


async def check_your_slots():
    non_zero_slots = get_slot_info()
    non_zero_slots_amol = list(non_zero_slots)
    non_zero_slots_shubham = list(
        map(lambda x: (x[0], x[1], x[2].astimezone(US_TIME_ZONE), x[3], x[4].astimezone(US_TIME_ZONE)), non_zero_slots))
    output_format = "checkvisaslots.com: Embassy {} has {} consular slots reported at {}. VAC slots are {} " \
                    "reported at {} "
    to_send_amol = list(map(lambda x: output_format.format(*x), non_zero_slots_amol))
    to_send_shubham = list(map(lambda x: output_format.format(*x), non_zero_slots_shubham))
    print('Found {} non zero slots'.format(len(to_send_amol)))
    if not to_send_amol:
        return
    for msg in to_send_shubham:
        await method_name(msg)
    for msg in to_send_amol:
        await client.send_message(AMOL_CONTACT_NUMBER, msg)


async def method_name(msg):
    await client.send_message(SHUBHAM_CONTACT_NUMBER, msg)


def read_telegram():
    # group_invites_to_ids was created using https://t.me/username_to_id_bot
    group_invites_to_ids = {'https://t.me/regularslotsupdates_h1_h4': -1001752378643,
                            'https://t.me/Regular_H1B_H4_VisaSlotsChecking': -1001452973962,
                            'https://t.me/StrictlyH1_H4_regular_visa_slots': -1001533015824,
                            'https://t.me/usaH1b': -1001763960124,
                            'https://t.me/+l9-_GQRncpFiZWNh': -762598041 # personal group https://t.me/+l9-_GQRncpFiZWNh/331
                            }
    group_ids_to_invites = {v: k for k, v in group_invites_to_ids.items()}

    # @client.on(events.NewMessage(chats=list(group_ids_to_invites.keys())))
    @client.on(events.NewMessage(chats=list(group_ids_to_invites.keys()), pattern='.*(?is)booked.*'))
    async def handler(event):
        message = event.message
        # sender_id = message.sender_id
        msg_id = message.id
        group_id = message.chat_id
        unknown = "Unknown"
        group_link = group_ids_to_invites.get(group_id, unknown)
        msg_link = '{}/{}'.format(group_link, msg_id) if group_link != unknown else unknown
        date_sent = message.date
        indian_time = date_sent.astimezone(IST_TIME_ZONE)
        us_time = date_sent.astimezone(US_TIME_ZONE)
        print("Received a msg({}) containing 'booked' at {} IST or {} PT".format(msg_link, indian_time, us_time))
        amol_msg = "Received a msg({}) containing 'booked' at {} IST ".format(msg_link, indian_time,)
        shubham_msg = "Received a msg({}) containing 'booked' at {} PT".format(msg_link, us_time)
        await client.send_message(SHUBHAM_CONTACT_NUMBER, shubham_msg)
        await client.send_message(AMOL_CONTACT_NUMBER, amol_msg)


if __name__ == '__main__':
    with TelegramClient(APP_NAME, API_ID, API_HASH) as client:
        print("Scheduling periodic job with {} seconds delay".format(str(CHECK_YOUR_VISA_SLOTS_DELAY_SECS)))
        schedule_asyncio_periodically(CHECK_YOUR_VISA_SLOTS_DELAY_SECS, check_your_slots)
        print('Starting to read telegram')
        read_telegram()
        client.run_until_disconnected()
        # chat_members = client.get_participants(-1001752378643)
        # a = client.get_entity(5128922473)
        print('Done with the script')

"""
cd /Users/shubhamgu/gitPersonal/solutions_in_python/visa
nohup python3.7 -u telethonlocal.py > logs.out 2>&1 &
[1] 75852
"""
