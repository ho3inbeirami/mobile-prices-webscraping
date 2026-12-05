import os
import pandas as pd
import pytz
from datetime import datetime
import web_scraping_utils as ws


# Scrape the data from different websites using ws module
hamrahtel, hamrahtel_raw, hamrahtel_dt = ws.scrap_hamrahtel()
eways, eways_raw, eways_dt = ws.scrap_eways()
aasood, aasood_raw, aasood_dt = ws.scrap_aasood()
digikala, digikala_raw, digikala_dt = ws.scrap_digikala(
    brands=['samsung', 'apple', 'xiaomi', 'nokia'])
kalatik, kalatik_raw, kalatik_dt = ws.scrap_kalatik()
technolife, technolife_raw, technolife_dt = ws.scrap_technolife()
b2bring, b2bring_raw, b2bring_dt = ws.scrap_b2bring()
technobiz, technobiz_raw, technobiz_dt = ws.scrap_technolife_business()


# Concatenate the data frames into one and save it as an Excel file
df = pd.concat([hamrahtel, eways, aasood, digikala, kalatik, technolife,
                b2bring, technobiz])
df.reset_index(inplace=True, drop=True)
tehran_tz = pytz.timezone('Asia/Tehran')
file_id = datetime.now(tehran_tz).strftime(f"all_%Y%m%d_%H%M")
path = os.path.join(os.getcwd(), 'documents')
df.to_excel(os.path.join(path, 'results', f'{file_id}.xlsx'), index=False)
