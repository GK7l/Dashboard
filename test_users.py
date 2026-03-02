import gspread
from google.oauth2.service_account import Credentials
import pandas as pd

SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive'
]

creds = Credentials.from_service_account_file('credentials.json', scopes=SCOPES)
client = gspread.authorize(creds)
SHEET_ID = '1RqzWe2MvPx2LH71YtCWay4I0Jritgtu86IU92_YgAWo'

users_sheet = client.open_by_key(SHEET_ID).worksheet('User_details')
df = pd.DataFrame(users_sheet.get_all_records())

print('Total users:', len(df))
print('\nFirst 5 users:')
print(df[['User id', 'Name', 'Role']].head(5).to_string())
print('\n\nUsers with different roles:')
print(df.groupby('Role')['User id'].count())
