import time
import pytz
import os
import warnings
import pandas as pd
from io import StringIO
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from Screenshot import Screenshot


def scrap_eways():
    start_time = time.time()
    path = os.path.join(os.getcwd(), 'documents')
    tehran_tz = pytz.timezone('Asia/Tehran')
    driver = webdriver.Edge('msedgedriver.exe')
    wait = WebDriverWait(driver, 2000)
    warnings.filterwarnings("ignore", category=FutureWarning)
    ob = Screenshot.Screenshot()
    driver.maximize_window()
    table = pd.DataFrame(columns=['product', 'price', 'website', 'timestamp'])
    company = 'eways'
    driver.get(
        'https://panel.eways.ir/Store/List/16777/2/2/0/1/0/10000000000?brands='
    )
    time.sleep(2)
    wait.until(ec.element_to_be_clickable(
        (By.XPATH, "//button[@class='swal2-cancel btn btn-danger']"))).click()
    time.sleep(5)
    wait.until(ec.element_to_be_clickable(
        (By.XPATH, "(//span[@class='toggle'])[2]"))).click()
    time.sleep(5)
    last_height = driver.execute_script("return document.body.scrollHeight")
    while True:
        driver.execute_script(f"window.scrollTo(0, {last_height - 1000});")
        time.sleep(5)
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            driver.execute_script(f"window.scrollTo(0, {new_height});")
            time.sleep(5)
            break
        last_height = new_height

    current_datetime = datetime.now(tehran_tz).replace(tzinfo=None)
    img_id = current_datetime.strftime(f'{company}_%Y%m%d_%H%M%S')
    ob.full_screenshot(driver,
                       save_path=os.path.join(path, 'screenshots'),
                       image_name=f'{img_id}.png')

    x = driver.find_element(By.XPATH, "/html/body").text
    persian_int = '۱۲۳۴۵۶۷۸۹۰'
    latin_int = '1234567890'
    translation_table = str.maketrans(persian_int, latin_int)
    data = x.translate(translation_table)
    data_file = StringIO(data)
    raw_df = pd.read_csv(data_file, sep=';')

    mask = raw_df.iloc[:, 0].str.contains(',')
    price_df = pd.DataFrame(raw_df[mask])

    product_list = []
    price_list = []
    for price_index in price_df.index:
        product_index = price_index - 1
        product_list.append(product_index)
        price_list.append(price_index)

    correct_price_df = price_df.loc[price_df.index.isin(price_list)]
    products_df = raw_df.loc[raw_df.index.isin(product_list)]

    products = products_df.reset_index(drop=True)
    products = products.rename(columns={products.columns[0]: 'product'})
    prices = correct_price_df.reset_index(drop=True)
    prices = prices.rename(columns={prices.columns[0]: 'price'})

    df = pd.concat([products, prices], axis=1).reset_index(drop=True)
    df['website'] = f'{company}.ir'
    df['timestamp'] = pd.to_datetime(current_datetime)

    pages = int(raw_df.iloc[-2, 0])
    if pages > 1:
        for i in range(1, pages):
            wait.until(ec.element_to_be_clickable(
                (By.XPATH,
                 "//a[@href='/store/list/16777/2/2/1/1/0/10000000000/?"
                 f"brands=&isMobile=false'][contains(.,'{i + 1}')]"))).click()
            time.sleep(5)
            last_height = driver.execute_script(
                "return document.body.scrollHeight")
            while True:
                driver.execute_script(f"window.scrollTo(0, "
                                      f"{last_height - 1000});")
                time.sleep(5)
                new_height = driver.execute_script(
                    "return document.body.scrollHeight")
                if new_height == last_height:
                    driver.execute_script(f"window.scrollTo(0, {new_height});")
                    time.sleep(5)
                    break
                last_height = new_height

            current_datetime = datetime.now(tehran_tz).replace(tzinfo=None)
            img_id = current_datetime.strftime(f'{company}_%Y%m%d_%H%M%S')
            ob.full_screenshot(
                driver,
                save_path=os.path.join(path, 'screenshots'),
                image_name=f'{img_id}.png')

            x = driver.find_element(By.XPATH, "/html/body").text
            persian_int = '۱۲۳۴۵۶۷۸۹۰'
            latin_int = '1234567890'
            translation_table = str.maketrans(persian_int, latin_int)
            data = x.translate(translation_table)
            data_file = StringIO(data)
            raw_df2 = pd.read_csv(data_file, sep=';')

            mask = raw_df2.iloc[:, 0].str.contains(',')
            price_df = pd.DataFrame(raw_df2[mask])

            product_list = []
            price_list = []
            for price_index in price_df.index:
                product_index = price_index - 1
                product_list.append(product_index)
                price_list.append(price_index)

            correct_price_df = price_df.loc[price_df.index.isin(price_list)]
            products_df = raw_df2.loc[raw_df2.index.isin(product_list)]

            products = products_df.reset_index(drop=True)
            products = products.rename(
                columns={products.columns[0]: 'product'})
            prices = correct_price_df.reset_index(drop=True)
            prices = prices.rename(columns={prices.columns[0]: 'price'})

            df2 = pd.concat([products, prices], axis=1).reset_index(drop=True)
            df2['website'] = f'{company}.ir'
            df2['timestamp'] = pd.to_datetime(current_datetime)
            df = pd.concat([df, df2], axis=0)
            raw_df = pd.concat([raw_df, raw_df2], axis=0)
    driver.close()
    table = pd.concat([table, df], axis=0)
    table.price = table.price.str.replace(",", "")
    table['part'] = table['price'].str.split(' ').str[1]
    table['part'] = table['part'].fillna(table['price'])
    table['price'] = table['part']
    table = table.drop('part', axis=1)

    table.price = table.price.astype(int)
    table.price = (table.price / 10).astype(int)  # change from Rial to Toman
    table.drop_duplicates(subset=['product', 'price'], inplace=True)
    table = table.reset_index(drop=True)

    file_id = datetime.now(tehran_tz).strftime(f"{company}_%Y%m%d_%H%M")
    table.to_excel(os.path.join(path, 'results', f'{file_id}.xlsx'),
                   index=False)
    raw_df.to_excel(os.path.join(path, 'results', f'raw_{file_id}.xlsx'),
                    index=False)
    end_time = time.time()
    execution_time = end_time - start_time
    minutes, seconds = divmod(execution_time, 60)
    print(f'{company}.ir finished. Models count: {len(table)}. '
          f'Execution time: {int(minutes)} minutes and {seconds:.0f} seconds.')
    return table, raw_df, current_datetime


def scrap_digikala(brands: list):
    start_time = time.time()
    path = os.path.join(os.getcwd(), 'documents')
    tehran_tz = pytz.timezone('Asia/Tehran')
    driver = webdriver.Edge('msedgedriver.exe')
    warnings.filterwarnings("ignore", category=FutureWarning)
    ob = Screenshot.Screenshot()
    driver.maximize_window()
    table = pd.DataFrame(columns=['product', 'price', 'website', 'timestamp'])
    raw_df = pd.DataFrame()
    company = 'digikala'
    brands = brands
    for brand in brands:
        driver.get(f'https://www.digikala.com/search/category-mobile-phone/'
                   f'{brand}/?has_selling_stock=1')
        time.sleep(6)

        last_height = driver.execute_script(
            "return document.body.scrollHeight")

        while True:
            driver.execute_script(f"window.scrollTo(0, {last_height - 2500});")
            time.sleep(6)
            new_height = driver.execute_script(
                "return document.body.scrollHeight")
            if new_height <= last_height:
                driver.execute_script(f"window.scrollTo(0, {new_height});")
                break
            last_height = new_height

        current_datetime = datetime.now(tehran_tz).replace(tzinfo=None)
        img_id = current_datetime.strftime(f'{company}_{brand}_%Y%m%d_%H%M%S')
        hide_elements = ["id=base_layout_desktop_fixed_header"]
        ob.full_screenshot(driver,
                           save_path=os.path.join(path, 'screenshots'),
                           image_name=f'{img_id}.png',
                           hide_elements=hide_elements)

        x = driver.find_element(By.XPATH, "/html/body").text
        persian_int = '۱۲۳۴۵۶۷۸۹۰'
        latin_int = '1234567890'
        translation_table = str.maketrans(persian_int, latin_int)
        data = x.translate(translation_table)
        data_file = StringIO(data)
        raw_df2 = pd.read_csv(data_file, sep=';')

        mask1 = raw_df2.iloc[:, 0].str.contains('گوشی موبایل')
        mask2 = raw_df2.iloc[:, 0].str.contains('مدل')
        mask = mask1 & mask2
        products_df = pd.DataFrame(raw_df2[mask])

        mask3 = raw_df2.iloc[:, 0].str.contains(',')
        mask4 = raw_df2.iloc[:, 0].str.contains('ناموجود')
        mask_price = mask3 | mask4
        price_df = pd.DataFrame(raw_df2[mask_price])

        max_index = [n for n in price_df.index][-1]
        drop_index = products_df[products_df.index > max_index].index
        products_df = products_df.drop(drop_index)

        product_list = []
        price_list = []
        for product_index in products_df.index:
            price = [n for n in price_df.index if n > product_index]
            price_index = min(price)
            product_list.append(product_index)
            price_list.append(price_index)

        correct_price_df = price_df.loc[price_df.index.isin(price_list)]
        products = products_df.reset_index(drop=True)
        products = products.rename(columns={products.columns[0]: 'product'})
        prices = correct_price_df.reset_index(drop=True)
        prices = prices.rename(columns={prices.columns[0]: 'price'})

        df = pd.concat([products, prices], axis=1).reset_index(drop=True)
        df['website'] = f'{company}.com'
        df['timestamp'] = pd.to_datetime(current_datetime)
        table = pd.concat([table, df], axis=0)
        raw_df = pd.concat([raw_df, raw_df2], axis=0)
    driver.close()
    table = table[table['price'] != 'ناموجود']
    table.price = table.price.str.replace(",", "")
    table.price = table.price.fillna(0)
    table.price = table.price.astype(int)
    table.drop_duplicates(subset=['product', 'price'], inplace=True)
    table = table.reset_index(drop=True)

    file_id = datetime.now(tehran_tz).strftime(f"{company}_%Y%m%d_%H%M")
    table.to_excel(os.path.join(path, 'results', f'{file_id}.xlsx'),
                   index=False)
    raw_df.to_excel(os.path.join(path, 'results', f'raw_{file_id}.xlsx'),
                    index=False)
    end_time = time.time()
    execution_time = end_time - start_time
    minutes, seconds = divmod(execution_time, 60)
    print(f'{company}.com finished. Models count: {len(table)}. '
          f'Execution time: {int(minutes)} minutes and {seconds:.0f} seconds.')
    return table, raw_df, current_datetime


def scrap_hamrahtel():
    start_time = time.time()
    path = os.path.join(os.getcwd(), 'documents')
    tehran_tz = pytz.timezone('Asia/Tehran')
    driver = webdriver.Edge('msedgedriver.exe')
    warnings.filterwarnings("ignore", category=FutureWarning)
    ob = Screenshot.Screenshot()
    driver.maximize_window()
    table = pd.DataFrame(columns=['product', 'price', 'website', 'timestamp'])
    company = 'hamrahtel'
    driver.get('https://hamrahtel.com/list/llp-20/'
               '%DA%AF%D9%88%D8%B4%DB%8C-%D9%85%D9%88%D8%A8%D8%A7%DB%8C%D9%'
               '84-2?in_stock=true')
    time.sleep(10)

    last_height = driver.execute_script("return document.body.scrollHeight")
    while True:
        driver.execute_script(f"window.scrollTo(0, {last_height - 3800});")
        time.sleep(5)
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            driver.execute_script(f"window.scrollTo(0, {new_height});")
            time.sleep(5)
            break
        last_height = new_height

    current_datetime = datetime.now(tehran_tz).replace(tzinfo=None)
    img_id = current_datetime.strftime(f'{company}_%Y%m%d_%H%M%S')
    ob.full_screenshot(driver,
                       save_path=os.path.join(path, 'screenshots'),
                       image_name=f'{img_id}.png')

    x = driver.find_element(By.XPATH, "/html/body").text
    persian_int = '۱۲۳۴۵۶۷۸۹۰'
    latin_int = '1234567890'
    translation_table = str.maketrans(persian_int, latin_int)
    data = x.translate(translation_table)
    data_file = StringIO(data)
    raw_df = pd.read_csv(data_file, sep=';')

    mask = raw_df.iloc[:, 0].str.contains('تومان|موجودیت')
    mask_df = pd.DataFrame(raw_df[mask])

    price_list = []
    for mask_index in mask_df.index:
        price_index = mask_index - 1
        price_list.append(price_index)

    correct_price_df = raw_df.loc[raw_df.index.isin(price_list)]
    products_df = raw_df[raw_df.iloc[:, 0].str.contains(r'[a-zA-Z]{3,}')]

    products = products_df.reset_index(drop=True)
    products = products.rename(columns={products.columns[0]: 'product'})
    prices = correct_price_df.reset_index(drop=True)
    prices = prices.rename(columns={prices.columns[0]: 'price'})
    driver.close()
    df = pd.concat([products, prices], axis=1).reset_index(drop=True)
    df['website'] = f'{company}.com'
    df['timestamp'] = pd.to_datetime(current_datetime)
    table = pd.concat([table, df], axis=0)
    table.price = table.price.str.replace("٬", "")
    table.price = table.price.apply(pd.to_numeric, errors='coerce')
    table = table[~table['price'].isna()]
    table.price = table.price.astype(int)
    table.drop_duplicates(subset=['product', 'price'], inplace=True)
    table = table.reset_index(drop=True)

    file_id = datetime.now(tehran_tz).strftime(f"{company}_%Y%m%d_%H%M")
    table.to_excel(os.path.join(path, 'results', f'{file_id}.xlsx'),
                   index=False)
    raw_df.to_excel(os.path.join(path, 'results', f'raw_{file_id}.xlsx'),
                    index=False)
    end_time = time.time()
    execution_time = end_time - start_time
    minutes, seconds = divmod(execution_time, 60)
    print(f'{company}.com finished. Models count: {len(table)}. '
          f'Execution time: {int(minutes)} minutes and {seconds:.0f} seconds.')
    return table, raw_df, current_datetime


def scrap_kalatik():
    start_time = time.time()
    path = os.path.join(os.getcwd(), 'documents')
    tehran_tz = pytz.timezone('Asia/Tehran')
    driver = webdriver.Edge('msedgedriver.exe')
    warnings.filterwarnings("ignore", category=FutureWarning)
    ob = Screenshot.Screenshot()
    driver.maximize_window()
    table = pd.DataFrame(columns=['product', 'price', 'website', 'timestamp'])
    company = 'kalatik'
    driver.get('https://kalatik.com/category/21/mobile?stock=1&sort=2')
    time.sleep(2)

    current_datetime = datetime.now(tehran_tz).replace(tzinfo=None)
    img_id = current_datetime.strftime(f'{company}_%Y%m%d_%H%M%S')
    ob.full_screenshot(driver,
                       save_path=os.path.join(path, 'screenshots'),
                       image_name=f'{img_id}.png')

    x = driver.find_element(By.XPATH, "/html/body").text
    persian_int = '۱۲۳۴۵۶۷۸۹۰'
    latin_int = '1234567890'
    translation_table = str.maketrans(persian_int, latin_int)
    data = x.translate(translation_table)
    data_file = StringIO(data)
    raw_df = pd.read_csv(data_file, sep=';')

    products_df = raw_df.loc[(raw_df.iloc[:, 0].str.contains('گوشی')) & (
        raw_df.iloc[:, 0].str.contains('\d'))]

    price_list = []
    for product_index in products_df.index:
        price_index = product_index + 1
        price_list.append(price_index)

    correct_price_df = raw_df.loc[raw_df.index.isin(price_list)]

    products = products_df.reset_index(drop=True)
    products = products.rename(columns={products.columns[0]: 'product'})
    prices = correct_price_df.reset_index(drop=True)
    prices = prices.rename(columns={prices.columns[0]: 'price'})
    # Remove all characters and letters and only keep numbers
    for col in prices.columns:
        prices[col] = prices[col].str.replace(r'[^0-9.]', '', regex=True)

    df = pd.concat([products, prices], axis=1).reset_index(drop=True)
    df['website'] = f'{company}.com'
    df['timestamp'] = pd.to_datetime(current_datetime)

    page_index = raw_df.loc[raw_df.iloc[:, 0] == 'بعدی'].index[0] - 1
    pages = int(raw_df.iloc[page_index, 0])
    if pages > 1:
        for i in range(1, pages):
            driver.get(
                'https://kalatik.com/products/cat/21/mobile?stock=1&sort=2&'
                f'page_no={i + 1}')
            time.sleep(2)

            current_datetime = datetime.now(tehran_tz).replace(tzinfo=None)
            img_id = current_datetime.strftime(f'{company}_%Y%m%d_%H%M%S')
            ob.full_screenshot(driver,
                               save_path=os.path.join(path, 'screenshots'),
                               image_name=f'{img_id}.png')

            x = driver.find_element(By.XPATH, "/html/body").text
            persian_int = '۱۲۳۴۵۶۷۸۹۰'
            latin_int = '1234567890'
            translation_table = str.maketrans(persian_int, latin_int)
            data = x.translate(translation_table)
            data_file = StringIO(data)
            raw_df2 = pd.read_csv(data_file, sep=';')

            products_df = raw_df2[
                (raw_df2.iloc[:, 0].str.contains(r'[a-zA-Z]{3,}')) &
                ~raw_df2.iloc[:, 0].str.contains('@')]

            price_list = []
            for product_index in products_df.index:
                price_index = product_index + 1
                price_list.append(price_index)

            correct_price_df = raw_df2.loc[raw_df2.index.isin(price_list)]
            products = products_df.reset_index(drop=True)
            products = products.rename(
                columns={products.columns[0]: 'product'})
            prices = correct_price_df.reset_index(drop=True)
            prices = prices.rename(columns={prices.columns[0]: 'price'})
            # Remove all characters and letters and only keep numbers
            for col in prices.columns:
                prices[col] = prices[col].str.replace(r'[^0-9.]', '',
                                                      regex=True)
            df2 = pd.concat([products, prices], axis=1).reset_index(drop=True)
            df2['website'] = f'{company}.com'
            df2['timestamp'] = pd.to_datetime(current_datetime)
            df = pd.concat([df, df2], axis=0)
            raw_df = pd.concat([raw_df, raw_df2], axis=0)
    driver.close()
    table = pd.concat([table, df], axis=0)
    table = table.loc[table.iloc[:, 1] != 'ناموجود']
    table.price = table.price.str.replace(",", "")
    table = table[table['price'] != '']
    table.price = table.price.astype(int)
    table = table.loc[table.iloc[:, 1] > 100000]
    table.drop_duplicates(subset=['product', 'price'], inplace=True)
    table = table.reset_index(drop=True)

    file_id = datetime.now(tehran_tz).strftime(f"{company}_%Y%m%d_%H%M")
    table.to_excel(os.path.join(path, 'results', f'{file_id}.xlsx'),
                   index=False)
    raw_df.to_excel(os.path.join(path, 'results', f'raw_{file_id}.xlsx'),
                    index=False)
    end_time = time.time()
    execution_time = end_time - start_time
    minutes, seconds = divmod(execution_time, 60)
    print(f'{company}.ir finished. Models count: {len(table)}. '
          f'Execution time: {int(minutes)} minutes and {seconds:.0f} seconds.')
    return table, raw_df, current_datetime


def scrap_technolife():
    start_time = time.time()
    path = os.path.join(os.getcwd(), 'documents')
    tehran_tz = pytz.timezone('Asia/Tehran')
    driver = webdriver.Edge('msedgedriver.exe')
    warnings.filterwarnings("ignore", category=FutureWarning)
    ob = Screenshot.Screenshot()
    driver.maximize_window()
    table = pd.DataFrame(columns=['product', 'price', 'website', 'timestamp'])
    company = 'technolife'
    driver.get('https://www.technolife.ir/product/list/69_800_801/%D8%AA%D9%'
               '85%D8%A7%D9%85%DB%8C-%DA%AF%D9%88%D8%B4%DB%8C%E2%80%8C%D9%87'
               '%D8%A7?code=69_800_801&plp=%D8%AA%D9%85%D8%A7%D9%85%DB%8C-%D'
               'A%AF%D9%88%D8%B4%DB%8C%E2%80%8C%D9%87%D8%A7&only_available='
               'true&page=1')
    time.sleep(5)

    current_datetime = datetime.now(tehran_tz).replace(tzinfo=None)
    img_id = current_datetime.strftime(f'{company}_%Y%m%d_%H%M%S')
    hide_elements = ["class=w-full fixed top-0 z-[1000] flex flex-col "
                     "border-b border-gray-300 bg-white"]
    ob.full_screenshot(driver,
                       save_path=os.path.join(path, 'screenshots'),
                       image_name=f'{img_id}.png',
                       hide_elements=hide_elements)

    x = driver.find_element(By.XPATH, "/html/body").text
    persian_int = '۱۲۳۴۵۶۷۸۹۰'
    latin_int = '1234567890'
    translation_table = str.maketrans(persian_int, latin_int)
    data = x.translate(translation_table)
    data_file = StringIO(data)
    raw_df = pd.read_csv(data_file, sep=';')

    price_df = raw_df[(raw_df.iloc[:, 0].str.contains('تومان')) &
                      (raw_df.iloc[:, 0].str.contains(r'[0-9]'))]

    persian_letter_pattern = r'[\u0600-\u06FF]'
    pr_df = raw_df[raw_df.iloc[:, 0].str.count(persian_letter_pattern) >= 3]
    product_list = []
    for index in price_df.index:
        index_list = [i for i in pr_df.index if i < index]
        product_index = max(index_list)
        product_list.append(product_index)
    products_df = raw_df.loc[raw_df.index.isin(product_list)]

    products = products_df.reset_index(drop=True)
    products = products.rename(columns={products.columns[0]: 'product'})
    prices = price_df.reset_index(drop=True)
    prices = prices.rename(columns={prices.columns[0]: 'price'})
    # Remove all characters and letters and only keep numbers
    for col in prices.columns:
        prices[col] = prices[col].str.replace(r'[^0-9.]', '',
                                              regex=True)

    df = pd.concat([products, prices], axis=1).reset_index(drop=True)
    df['website'] = f'{company}.ir'
    df['timestamp'] = pd.to_datetime(current_datetime)

    for i in range(2, 100):
        m = raw_df.loc[
            raw_df.iloc[:, 0] == 'قیمت روز گوشی موبایل'].index.tolist()
        pages = int(raw_df.iloc[m[0] - 1, 0])
        if i <= pages:
            driver.get(
                'https://www.technolife.ir/product/list/69_800_801/%D8%AA%D9%'
                '85%D8%A7%D9%85%DB%8C-%DA%AF%D9%88%D8%B4%DB%8C%E2%80%8C%D9%87'
                '%D8%A7?code=69_800_801&plp=%D8%AA%D9%85%D8%A7%D9%85%DB%8C-%D'
                'A%AF%D9%88%D8%B4%DB%8C%E2%80%8C%D9%87%D8%A7&only_available='
                f'true&page={i}')
            time.sleep(5)

            current_datetime = datetime.now(tehran_tz).replace(tzinfo=None)
            img_id = current_datetime.strftime(f'{company}_%Y%m%d_%H%M%S')
            ob.full_screenshot(driver,
                               save_path=os.path.join(path, 'screenshots'),
                               image_name=f'{img_id}.png',
                               hide_elements=hide_elements)

            x = driver.find_element(By.XPATH, "/html/body").text
            persian_int = '۱۲۳۴۵۶۷۸۹۰'
            latin_int = '1234567890'
            translation_table = str.maketrans(persian_int, latin_int)
            data = x.translate(translation_table)
            data_file = StringIO(data)
            raw_df2 = pd.read_csv(data_file, sep=';')

            price_df = raw_df2[(raw_df2.iloc[:, 0].str.contains('تومان')) &
                               (raw_df2.iloc[:, 0].str.contains(r'[0-9]'))]

            persian_letter_pattern = r'[\u0600-\u06FF]'
            pr_df = raw_df2[
                raw_df2.iloc[:, 0].str.count(persian_letter_pattern) >= 3]
            product_list = []
            for index in price_df.index:
                index_list = [i for i in pr_df.index if i < index]
                product_index = max(index_list)
                product_list.append(product_index)
            products_df = raw_df2.loc[raw_df2.index.isin(product_list)]

            products = products_df.reset_index(drop=True)
            products = products.rename(
                columns={products.columns[0]: 'product'})
            prices = price_df.reset_index(drop=True)
            prices = prices.rename(columns={prices.columns[0]: 'price'})
            # Remove all characters and letters and only keep numbers
            for col in prices.columns:
                prices[col] = prices[col].str.replace(r'[^0-9.]', '',
                                                      regex=True)

            df2 = pd.concat([products, prices], axis=1).reset_index(drop=True)
            df2['website'] = f'{company}.ir'
            df2['timestamp'] = pd.to_datetime(current_datetime)

            df = pd.concat([df, df2], axis=0)
            raw_df = pd.concat([raw_df, raw_df2], axis=0)
        else:
            break
    driver.close()
    table = pd.concat([table, df], axis=0)
    table.price = table.price.str.replace(",", "")
    table.price = table.price.astype(int)
    table.drop_duplicates(subset=['product', 'price'], inplace=True)
    table = table.reset_index(drop=True)

    file_id = datetime.now(tehran_tz).strftime(f"{company}_%Y%m%d_%H%M")
    table.to_excel(os.path.join(path, 'results', f'{file_id}.xlsx'),
                   index=False)
    raw_df.to_excel(os.path.join(path, 'results', f'raw_{file_id}.xlsx'),
                    index=False)
    end_time = time.time()
    execution_time = end_time - start_time
    minutes, seconds = divmod(execution_time, 60)
    print(f'{company}.ir finished. Models count: {len(table)}. '
          f'Execution time: {int(minutes)} minutes and {seconds:.0f} seconds.')
    return table, raw_df, current_datetime


def scrap_aasood():
    start_time = time.time()
    path = os.path.join(os.getcwd(), 'documents')
    tehran_tz = pytz.timezone('Asia/Tehran')
    driver = webdriver.Edge('msedgedriver.exe')
    wait = WebDriverWait(driver, 2000)
    warnings.filterwarnings("ignore", category=FutureWarning)
    ob = Screenshot.Screenshot()
    driver.maximize_window()
    table = pd.DataFrame(columns=['product', 'price', 'website', 'timestamp'])
    company = 'aasood'
    driver.get('https://aasood.com/product-list/200001/Mobile')
    time.sleep(3)

    current_datetime = datetime.now(tehran_tz).replace(tzinfo=None)
    img_id = current_datetime.strftime(f'{company}_%Y%m%d_%H%M%S')
    hide_elements = ["class=header_header__paIZA"]
    ob.full_screenshot(driver,
                       save_path=os.path.join(path, 'screenshots'),
                       image_name=f'{img_id}.png',
                       hide_elements=hide_elements)

    x = driver.find_element(By.XPATH, "/html/body").text
    persian_int = '۱۲۳۴۵۶۷۸۹۰'
    latin_int = '1234567890'
    translation_table = str.maketrans(persian_int, latin_int)
    data = x.translate(translation_table)
    data_file = StringIO(data)
    raw_df = pd.read_csv(data_file, sep=';')

    price_df = raw_df[raw_df.iloc[:, 0].str.contains(',')]
    product_list = []
    for index in price_df.index:
        product_index = index - 1
        product_list.append(product_index)
    products_df = raw_df.loc[raw_df.index.isin(product_list)]

    products = products_df.reset_index(drop=True)
    products = products.rename(columns={products.columns[0]: 'product'})
    prices = price_df.reset_index(drop=True)
    prices = prices.rename(columns={prices.columns[0]: 'price'})

    df = pd.concat([products, prices], axis=1).reset_index(drop=True)
    df['website'] = f'{company}.com'
    df['timestamp'] = pd.to_datetime(current_datetime)
    m = raw_df.loc[raw_df.iloc[:, 0] == 'بازگشت به بالا'].index.tolist()
    pages = int(raw_df.iloc[m[0] - 1, 0])

    for i in range(2, 100):
        if i <= pages:
            wait.until(ec.element_to_be_clickable(
                (By.XPATH, f"//button[contains(.,'{i}')]"))).click()
            current_datetime = datetime.now(tehran_tz).replace(tzinfo=None)
            img_id = current_datetime.strftime(f'{company}_%Y%m%d_%H%M%S')
            ob.full_screenshot(driver,
                               save_path=os.path.join(path, 'screenshots'),
                               image_name=f'{img_id}.png',
                               hide_elements=hide_elements)

            x = driver.find_element(By.XPATH, "/html/body").text
            persian_int = '۱۲۳۴۵۶۷۸۹۰'
            latin_int = '1234567890'
            translation_table = str.maketrans(persian_int, latin_int)
            data = x.translate(translation_table)
            data_file = StringIO(data)
            raw_df2 = pd.read_csv(data_file, sep=';')

            price_df = raw_df2[raw_df2.iloc[:, 0].str.contains(',')]
            product_list = []
            for index in price_df.index:
                product_index = index - 1
                product_list.append(product_index)
            products_df = raw_df2.loc[raw_df2.index.isin(product_list)]

            products = products_df.reset_index(drop=True)
            products = products.rename(
                columns={products.columns[0]: 'product'})
            prices = price_df.reset_index(drop=True)
            prices = prices.rename(columns={prices.columns[0]: 'price'})

            df2 = pd.concat([products, prices], axis=1).reset_index(drop=True)
            df2['website'] = f'{company}.com'
            df2['timestamp'] = pd.to_datetime(current_datetime)
            df = pd.concat([df, df2], axis=0)
            raw_df = pd.concat([raw_df, raw_df2], axis=0)
        else:
            break
    driver.close()
    table = pd.concat([table, df], axis=0)
    table.price = table.price.str.replace(",", "")
    table.price = table.price.astype(int)
    table.drop_duplicates(subset=['product', 'price'], inplace=True)
    table = table.reset_index(drop=True)

    file_id = datetime.now(tehran_tz).strftime(f"{company}_%Y%m%d_%H%M")
    table.to_excel(os.path.join(path, 'results', f'{file_id}.xlsx'),
                   index=False)
    raw_df.to_excel(os.path.join(path, 'results', f'raw_{file_id}.xlsx'),
                    index=False)
    end_time = time.time()
    execution_time = end_time - start_time
    minutes, seconds = divmod(execution_time, 60)
    print(f'{company}.com finished. Models count: {len(table)}. '
          f'Execution time: {int(minutes)} minutes and {seconds:.0f} seconds.')
    return table, raw_df, current_datetime


def scrap_b2bring():
    start_time = time.time()
    path = os.path.join(os.getcwd(), 'documents')
    tehran_tz = pytz.timezone('Asia/Tehran')
    driver = webdriver.Edge('msedgedriver.exe')
    wait = WebDriverWait(driver, 2000)
    warnings.filterwarnings("ignore", category=FutureWarning)
    ob = Screenshot.Screenshot()
    driver.maximize_window()
    company = 'b2bring'
    driver.get(
        'https://b2bring.com/fa/%D9%84%DB%8C%D8%B3%D8%AA-%D9%85%D8%AD%D8%B5%D9'
        '%88%D9%84%D8%A7%D8%AA/%D9%85%D9%88%D8%A8%D8%A7%DB%8C%D9%84-%D9%88-%D8'
        '%AA%D8%A8%D9%84%D8%AA/%D8%B5%D9%81%D8%AD%D9%87/1/%D8%AA%D8%B9%D8%AF%D'
        '8%A7%D8%AF-%D8%AF%D8%B1-%D8%B5%D9%81%D8%AD%D9%87/20'
    )
    # Scroll down
    wait.until(ec.element_to_be_clickable(
        (By.XPATH, "//button[@id='najva-popup-reject-button']"))).click()
    c = 500
    while True:
        driver.execute_script(f"window.scrollTo(0, {c});")
        time.sleep(2)
        c += 500
        if c >= driver.execute_script("return document.body.scrollHeight"):
            break
    # Take screenshot
    current_datetime = datetime.now(tehran_tz).replace(tzinfo=None)
    img_id = current_datetime.strftime(f'{company}_%Y%m%d_%H%M%S')
    hide_elements = ["class=menu pull-left menufix"]
    ob.full_screenshot(driver,
                       save_path=os.path.join(path, 'screenshots'),
                       image_name=f'{img_id}.png',
                       hide_elements=hide_elements)
    # Get raw data
    x = driver.find_element(By.XPATH, "/html/body").text
    persian_int = '۱۲۳۴۵۶۷۸۹۰'
    latin_int = '1234567890'
    translation_table = str.maketrans(persian_int, latin_int)
    data = x.translate(translation_table)
    data_file = StringIO(data)
    raw_df = pd.read_csv(data_file, sep=';')

    price = raw_df[raw_df.iloc[:, 0].str.contains('تومان')].rename(
        columns={raw_df.columns[0]: 'price'})
    price['price'] = price['price'].str.replace(r'[^0-9.]', '', regex=True)
    price = price[price['price'] != ''].astype(int)
    product = raw_df.iloc[price.index - 1].rename(
        columns={raw_df.columns[0]: 'product'})
    not_available = raw_df.iloc[price.index + 1].rename(
        columns={raw_df.columns[0]: 'not_available'})
    table = pd.concat([product.reset_index(drop=True),
                       price.reset_index(drop=True),
                       not_available.reset_index(drop=True)], axis=1)
    table = table[table['not_available'] != 'ناموجود'].drop(
        'not_available', axis=1).reset_index(drop=True)
    table['website'] = f'{company}.com'
    table['timestamp'] = pd.to_datetime(current_datetime)
    driver.close()
    file_id = datetime.now(tehran_tz).strftime(f"{company}_%Y%m%d_%H%M")
    table.to_excel(os.path.join(path, 'results', f'{file_id}.xlsx'),
                   index=False)
    raw_df.to_excel(os.path.join(path, 'results', f'raw_{file_id}.xlsx'),
                    index=False)
    end_time = time.time()
    execution_time = end_time - start_time
    minutes, seconds = divmod(execution_time, 60)
    print(f'{company}.com finished. Models count: {len(table)}. '
          f'Execution time: {int(minutes)} minutes and {seconds:.0f} seconds.')
    return table, raw_df, current_datetime


def scrap_technolife_business():
    start_time = time.time()
    path = os.path.join(os.getcwd(), 'documents')
    tehran_tz = pytz.timezone('Asia/Tehran')
    driver = webdriver.Edge('msedgedriver.exe')
    warnings.filterwarnings("ignore", category=FutureWarning)
    ob = Screenshot.Screenshot()
    driver.maximize_window()
    table = pd.DataFrame(columns=['product', 'price', 'website', 'timestamp'])
    company = 'technolifebusiness'
    driver.get('https://www.technolifebusiness.ir/product/list/69_800_801/%D8%'
               'AA%D9%85%D8%A7%D9%85%DB%8C-%DA%AF%D9%88%D8%B4%DB%8C%E2%80%8C%D'
               '9%87%D8%A7?code=69_800_801&plp=%D8%AA%D9%85%D8%A7%D9%85%DB%8C-'
               '%DA%AF%D9%88%D8%B4%DB%8C%E2%80%8C%D9%87%D8%A7&page=1'
               '&only_available=true')
    time.sleep(5)

    current_datetime = datetime.now(tehran_tz).replace(tzinfo=None)
    img_id = current_datetime.strftime(f'{company}_%Y%m%d_%H%M%S')

    ob.full_screenshot(driver,
                       save_path=os.path.join(path, 'screenshots'),
                       image_name=f'{img_id}.png')

    x = driver.find_element(By.XPATH, "/html/body").text
    persian_int = '۱۲۳۴۵۶۷۸۹۰'
    latin_int = '1234567890'
    translation_table = str.maketrans(persian_int, latin_int)
    data = x.translate(translation_table)
    data_file = StringIO(data)
    raw_df = pd.read_csv(data_file, sep=';')

    price_df = raw_df[(raw_df.iloc[:, 0].str.contains('تومان')) &
                      (raw_df.iloc[:, 0].str.contains(r'[0-9]'))]

    persian_letter_pattern = r'[\u0600-\u06FF]'
    pr_df = raw_df[raw_df.iloc[:, 0].str.count(persian_letter_pattern) >= 3]
    product_list = []
    for index in price_df.index:
        index_list = [i for i in pr_df.index if i < index]
        product_index = max(index_list)
        product_list.append(product_index)
    products_df = raw_df.loc[raw_df.index.isin(product_list)]

    products = products_df.reset_index(drop=True)
    products = products.rename(columns={products.columns[0]: 'product'})
    prices = price_df.reset_index(drop=True)
    prices = prices.rename(columns={prices.columns[0]: 'price'})
    # Remove all characters and letters and only keep numbers
    for col in prices.columns:
        prices[col] = prices[col].str.replace(r'[^0-9.]', '',
                                              regex=True)

    df = pd.concat([products, prices], axis=1).reset_index(drop=True)
    df['website'] = f'{company}.ir'
    df['timestamp'] = pd.to_datetime(current_datetime)
    df = df[~df['product'].str.contains('قیمت|تومان')].reset_index(drop=True)
    for i in range(2, 100):
        m = raw_df.loc[
            raw_df.iloc[:, 0] == 'قیمت روز گوشی موبایل'].index.tolist()
        pages = int(raw_df.iloc[m[0] - 1, 0])
        if i <= pages:
            driver.get(
               'https://www.technolifebusiness.ir/product/list/69_800_801/%D8%'
               'AA%D9%85%D8%A7%D9%85%DB%8C-%DA%AF%D9%88%D8%B4%DB%8C%E2%80%8C%D'
               '9%87%D8%A7?code=69_800_801&plp=%D8%AA%D9%85%D8%A7%D9%85%DB%8C-'
               f'%DA%AF%D9%88%D8%B4%DB%8C%E2%80%8C%D9%87%D8%A7&page={i}'
               '&only_available=true')
            time.sleep(5)

            current_datetime = datetime.now(tehran_tz).replace(tzinfo=None)
            img_id = current_datetime.strftime(f'{company}_%Y%m%d_%H%M%S')
            ob.full_screenshot(driver,
                               save_path=os.path.join(path, 'screenshots'),
                               image_name=f'{img_id}.png')

            x = driver.find_element(By.XPATH, "/html/body").text
            persian_int = '۱۲۳۴۵۶۷۸۹۰'
            latin_int = '1234567890'
            translation_table = str.maketrans(persian_int, latin_int)
            data = x.translate(translation_table)
            data_file = StringIO(data)
            raw_df2 = pd.read_csv(data_file, sep=';')

            price_df = raw_df2[(raw_df2.iloc[:, 0].str.contains('تومان')) &
                               (raw_df2.iloc[:, 0].str.contains(r'[0-9]'))]

            persian_letter_pattern = r'[\u0600-\u06FF]'
            pr_df = raw_df2[
                raw_df2.iloc[:, 0].str.count(persian_letter_pattern) >= 3]
            product_list = []
            for index in price_df.index:
                index_list = [i for i in pr_df.index if i < index]
                product_index = max(index_list)
                product_list.append(product_index)
            products_df = raw_df2.loc[raw_df2.index.isin(product_list)]

            products = products_df.reset_index(drop=True)
            products = products.rename(
                columns={products.columns[0]: 'product'})
            prices = price_df.reset_index(drop=True)
            prices = prices.rename(columns={prices.columns[0]: 'price'})
            # Remove all characters and letters and only keep numbers
            for col in prices.columns:
                prices[col] = prices[col].str.replace(r'[^0-9.]', '',
                                                      regex=True)

            df2 = pd.concat([products, prices], axis=1).reset_index(drop=True)
            df2['website'] = f'{company}.ir'
            df2['timestamp'] = pd.to_datetime(current_datetime)
            df2 = df2[~df2['product'].str.contains('قیمت|تومان')].reset_index(
                drop=True)
            df = pd.concat([df, df2], axis=0)
            raw_df = pd.concat([raw_df, raw_df2], axis=0)
        else:
            break
    driver.close()
    table = pd.concat([table, df], axis=0)
    table.price = table.price.str.replace(",", "")
    table.price = table.price.astype(int)
    table.drop_duplicates(subset=['product', 'price'], inplace=True)
    table = table.reset_index(drop=True)

    file_id = datetime.now(tehran_tz).strftime(f"{company}_%Y%m%d_%H%M")
    table = table[table['product'].str.contains('گوشی')].reset_index(drop=True)
    table.to_excel(os.path.join(path, 'results', f'{file_id}.xlsx'),
                   index=False)
    raw_df.to_excel(os.path.join(path, 'results', f'raw_{file_id}.xlsx'),
                    index=False)
    end_time = time.time()
    execution_time = end_time - start_time
    minutes, seconds = divmod(execution_time, 60)
    print(f'{company}.ir finished. Models count: {len(table)}. '
          f'Execution time: {int(minutes)} minutes and {seconds:.0f} seconds.')
    return table, raw_df, current_datetime
