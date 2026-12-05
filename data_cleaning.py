import re
import numpy as np
import pandas as pd


def network(text):
    # Define a regex that matches the word 4G as a whole word
    pattern = r"(?<!\S)(?:4G)(?=\W|$)"
    # Find all the matches of the pattern in the text and store them in a list
    matches = re.findall(pattern, text)
    # If the list is empty, return an empty string
    if not matches:
        return ''
    # Otherwise, return the first match and strip any whitespace around it
    return matches[0].strip()


def memory(text):
    # Clean some exceptions
    text = re.sub(r"\bظرفیت64\b", 'ظرفیت 64', text, flags=re.IGNORECASE)
    # Define a regex that matches memory size in GB or TB, such as 32GB, یکTB
    pattern = r"\b(?:32|64|128|256|512|1|یک)(?:G|T)B\b"
    # Find all the matches of the pattern in the text and store them in a list
    matches = re.findall(pattern, text)
    # If the list is empty, try another pattern that matches the memory size
    # without GB or TB, such as 32, 64, یک, etc.
    if not matches:
        pattern = r"\b(?:32|64|128|256|512|1|یک)\b"
        matches = re.findall(pattern, text)
        # If the list is still empty, try another pattern that matches the
        # memory size in Persian, such as 32گیگابایت, etc.
        if not matches:
            pattern = r"((?:32|64|128|256|512))گیگابایت"
            matches = re.findall(pattern, text)
            # If the list is still empty, set the text to an empty string
            if not matches:
                text = ''
            # Otherwise, set the text to the first match from the list
            else:
                text = matches[0].strip()
        else:
            text = matches[0].strip()
    else:
        text = matches[0].strip()
    # Define a dictionary that maps some memory size names to their numerical
    # values, such as 1 or یک to 1024
    name_dict = {'1': '1024', '1TB': '1024', 'یک': '1024'}
    text = name_dict.get(text, text)
    # Remove any non-digit character from the text
    text = re.sub('\\D', '', text)
    return text


def ram(text):
    # Define a regex that matches the RAM size in GB, such as 2, 4, 8, 16, etc.
    pattern = r"(?:^|\D)(?:2|3|4|6|8|12|16)(?!\d)"
    # Find all the matches of the pattern in the text and store them in a list
    matches = re.findall(pattern, text)
    # If the list is empty, return an empty string
    if not matches:
        return ''
    # Otherwise, set the text to the last match and strip it
    text = matches[-1].strip()
    # Remove any non-digit character from the text
    text = re.sub(r'\D', '', text)
    return text


def origin(text):
    # Define a regex that matches the origin of a product
    pattern = re.compile(
        r"(vietnam|india|china|global|هند|ویتنام|چین|گلوبال)",
        re.IGNORECASE)
    # Find all the matches of the pattern in the text and store them in a list
    matches = pattern.findall(text)
    # If the list is empty, return an empty string
    if not matches:
        return ''
    # Otherwise, return the last match from the list and strip it
    return matches[-1].strip()


# Define a function named active that takes a text as an argument
def active(text):
    # Define a regex that matches the words non active, not active,
    # or نات اکتیو, ignoring the case
    pattern = re.compile(
        r"(non active|not active|نات اکتیو)", re.IGNORECASE)
    # Find all the matches of the pattern in the text and store them in a list
    matches = pattern.findall(text)
    # If the list is empty, set the text to an empty string
    if not matches:
        text = ''
    # Otherwise, set the text to first match, strip and convert to lower case
    else:
        text = matches[0].strip().lower()
    # Define a dictionary that maps some words to their synonyms
    name_dict = {'non active': 'not active', 'نات اکتیو': 'not active'}
    # Get the value of the text from the dictionary if it exists,
    # otherwise keep it as it is
    text = name_dict.get(text, text)
    return text.title()


def apple_region(text):
    # Define a regex that matches the apple region codes
    pattern = re.compile(
        r"(CHA|ZDA|BA|LLA|JA|THA|ZAA|LZA|ZPA|AAA|B/A|AA/A|ZD/A|LL/A|TH/A|LZ/A|"
        r"ZA/A|ZP/A|CH/A|CH|J/A|HN/A|HNA|HB/A|HBA|CN/A|CNA)")
    # Find all the matches of the pattern in the text and store them in a list
    matches = pattern.findall(text)
    # If the list is empty, return an empty string
    if not matches:
        return ''
    # Otherwise, set the result to the first match from the list and
    # remove any non-alphanumeric character from it
    result = re.sub("[^A-Za-z0-9 ]", '', matches[0], flags=re.IGNORECASE)
    return result.strip()


def brand(text):
    # Define a regex that matches the brand names of mobile phones
    pattern = re.compile(
        r"(samsung|nokia|xiaomi|galaxy|daria|poco|redmi|honor|huawei|iphone|"
        r"hisense|tcl|glx|orod|gplus|nothing|"
        r"تی سی ال|جی ال ایکس|ارود|نوکيا|جی پلاس|پوکو|شیائومی|آنر|ریلمی|نوکیا"
        r"|سامسونگ|اپل|هواوی|داریا|ویکو|موتورولا"
        r"|تکنو|هوآوی|وان پلاس|دوجی|هایسنس)",
        re.IGNORECASE)
    # Find all the matches of the pattern in the text and store them in a list
    matches = pattern.findall(text)
    # If the list is empty, set the text to an empty string
    if not matches:
        text = ''
    # Otherwise, set the text to the first match from the list and strip
    # any whitespace around it and convert it to lower case
    else:
        text = matches[0].strip().lower()
    # Define a dictionary that maps some brand names to their standard forms
    name_dict = {'galaxy': 'samsung', 'redmi': 'xiaomi', 'poco': 'xiaomi',
                 'وان پلاس': 'one plus', 'هوآوی': 'huawei', 'تکنو': 'tecno',
                 'موتورولا': 'motorola', 'ویکو': 'vico', 'داریا': 'daria',
                 'هواوی': 'huawei', 'اپل': 'iphone', 'سامسونگ': 'samsung',
                 'نوکیا': 'nokia', 'ریلمی': 'realme', 'آنر': 'honor',
                 'شیائومی': 'xiaomi', 'پوکو': 'xiaomi', 'جی پلاس': 'gplus',
                 'نوکيا': 'nokia', 'ارود': 'orod', 'جی ال ایکس': 'glx',
                 'تی سی ال': 'tcl', 'دوجی': 'doogee', 'هایسنس': 'hisense'}
    # Get the value of the text from the dictionary if it exists,
    # otherwise keep it as it is
    text = name_dict.get(text, text)
    return text.title()


def clean_product(row):
    # Replace the plus signs that are stuck to English words with 'Plus'
    product = re.sub(r'([a-zA-Z0-9]+)\+(\s)', r'\1 Plus\2', row['product'])
    # Clean for misspelling and handle exceptions
    product = re.sub(r"\bردمی\b", 'Redmi', product, flags=re.IGNORECASE)
    product = re.sub(r"\bنوت\b", 'Note', product, flags=re.IGNORECASE)
    product = re.sub(r"\bپرو\b", 'Pro', product, flags=re.IGNORECASE)
    product = re.sub(r"\bPoco\b", '', product, flags=re.IGNORECASE)
    product = re.sub(r"\bMi\b", '', product, flags=re.IGNORECASE)
    product = re.sub(r"\b2023|2022\b", '', product, flags=re.IGNORECASE)
    product = re.sub(r"\bA03Core\b", 'A03 Core', product, flags=re.IGNORECASE)
    product = re.sub(r"\bA145F/DS\b", '', product, flags=re.IGNORECASE)
    product = re.sub(r"\bpluse\b", 'plus', product, flags=re.IGNORECASE)
    # Remove any non-alphanumeric character from the product
    product = re.sub("[^A-Za-z0-9 ]", '', product, flags=re.IGNORECASE)
    # Remove the network value from the product
    product = re.sub(r'\b' + re.escape(row['network']) + r'\b', '', product)
    # Remove the origin value from the product
    product = re.sub(row['origin'], '', product)
    # Remove any word that contains GB or RAM from the product
    product = re.sub(r"\S*(GB|RAM)\S*", '', product, flags=re.IGNORECASE)
    # Remove any Persian character from the product
    result = re.sub(r"[\u0600-\u06FF]+", '', product)
    # Define a list of words to remove from the product
    to_remove = ['galaxy', 'samsung', 'xiaomi', 'honor', 'mobile', 'nokia',
                 'huawei', 'not active', 'non active', '1TB', '8galaxy']
    # Define a regex that matches any word in the list, ignoring the case
    to_remove_re = re.compile(r"\b(" + "|".join(to_remove) + r")\b",
                              re.IGNORECASE)
    # Remove any word that matches the pattern from the result
    result = re.sub(to_remove_re, '', result)
    # Remove any word that starts with sm from the result using
    result = re.sub(r"\bsm\w*", '', result, flags=re.IGNORECASE)
    # Remove any word that starts with 'a' followed by four digits
    result = re.sub(r"\ba\d\d\d\d", '', result, flags=re.IGNORECASE)
    # Remove any word that is 5g from the result
    result = re.sub(r"\b5g\b", '', result, flags=re.IGNORECASE)
    # Remove any word that has seven to ten letters followed by g or p
    result = re.sub(r"\b\w{7,10}[gpan]\b", '', result, flags=re.IGNORECASE)
    # Remove any word that starts with vit or viet from the result
    result = re.sub(r"\b(vit|viet)\w*", '', result, flags=re.IGNORECASE)
    # Remove the space between fold or flip and a number from the result
    result = re.sub(r"\b(fold|flip) (\d+)\b", r"\1\2", result,
                    flags=re.IGNORECASE)
    # Remove any word that is cn, ne, p or 12g from the result
    result = re.sub(r"\b(cn|ne|p|12g)\b", '', result, flags=re.IGNORECASE)
    # Remove multiple spaces with a single space from the result
    result = re.sub(" +", " ", result).strip()
    # Define a regular expression pattern that matches a space followed by
    # a number at the end of string if it was not followed by 'Note' or 'edmi'
    trailing_num_re = re.compile(r"(?<!Note|edmi) \d+$")
    # Remove any trailing number from the result
    result = re.sub(trailing_num_re, '', result)
    # Remove the brand value from the result
    result = re.sub(row['brand'], '', result, flags=re.IGNORECASE)
    # Remove the active value from the result
    result = re.sub(row['active'], '', result, flags=re.IGNORECASE)
    # Remove the region value from the result
    result = re.sub(row['region'], '', result)
    # Add a space between a number and Ultra in the result
    result = re.sub(r"(\d+)(Ultra)", r"\1 \2", result, flags=re.IGNORECASE)
    # Return the cleaned product as the output and strip it
    return result.title().strip()


def cleaned_df(df: pd.DataFrame):
    # Apply the network function to the product column of the DataFrame
    # and store the result in a new column named network
    df['network'] = df['product'].apply(network)
    # Apply the memory function to the product column of the DataFrame
    # and store the result in a new column named memory
    df['memory'] = df['product'].apply(memory)
    # Apply the ram function to the product column of the DataFrame
    # and store the result in a new column named ram
    df['ram'] = df['product'].apply(ram)
    # Apply the origin function to the product column of the DataFrame
    # and store the result in a new column named origin
    df['origin'] = df['product'].apply(origin)
    # Apply the brand function to the product column of the DataFrame
    # and store the result in a new column named brand
    df['brand'] = df['product'].apply(brand)
    # Apply the active function to the product column of the DataFrame
    # and store the result in a new column named active
    df['active'] = df['product'].apply(active)
    # Apply the apple_region function to the product column of the DataFrame
    # and store the result in a new column named region
    df['region'] = df['product'].apply(apple_region)
    # Apply the clean_product function to each row of the DataFrame
    # and store the result in a new column named clean_product
    df['clean_product'] = df.apply(clean_product, axis=1)
    df['clean_product'] = np.where(
        df['clean_product'] == '13  128 4', '13  128', df['clean_product'])
    df['clean_product'] = np.where(
        df['clean_product'] == '8 Redmi Note 12', 'Redmi Note 12',
        df['clean_product'])
    # Replace any empty value in the active column with 'active'
    # if the brand is 'iPhone'
    df['active'] = np.where((df.brand == 'Iphone') & (df.active == ''),
                            'Active', df.active)
    # Replace any value of 'CH' in the region column with 'CHA'
    df['region'] = np.where(df.region == 'CH', 'CHA', df.region)
    # Replace any value in the ram column with an empty string
    # if the brand is 'iPhone'
    df['ram'] = np.where(df.brand == 'Iphone', '', df.ram)
    # Concatenate the values of brand, clean_product, active, ram, and memory
    # columns for each row and store them in a new column named model
    df['model'] = df[
        ['brand', 'clean_product', 'region', 'active', 'ram', 'memory']].apply(
        lambda row: ' '.join(row.values.astype(str)), axis=1)
    # Remove any repetitive word except "12" within each value of the model
    df['model'] = df['model'].apply(
        lambda x: re.sub(r'\b(?!12\b)(\d+)\b(?=.*\b\1\b)', '', x))
    # Remove any multiple space within each value of the model column
    # with a single space using regular expression substitution
    df['model'] = df['model'].apply(lambda x:
                                    re.sub(" +", " ", x).strip())
    # Replace "Iphone" with "iPhone" in the column "model"
    df['model'] = df['model'].str.replace('Iphone', 'iPhone')
    # Replace Samsung with Samsung SM-B315E, because previous lines removes all
    # words which starts with sm, so this model of Samsung becomes removed
    df['model'] = np.where(df.model == 'Samsung', 'Samsung SM-B315E', df.model)
    # Replace "Xiaomi Note" with "Xiaomi Redmi Note" in the "model" column
    df['model'] = df['model'].replace("Xiaomi Note", "Xiaomi Redmi Note",
                                      regex=True)
    # Convert brand to title case
    df['brand'] = df['brand'].str.title()
    # Replace "Iphone" with "iPhone" in the column "brand"
    df["brand"] = df["brand"].str.replace("Iphone", "iPhone")
    # Return the cleaned DataFrame as the output of the function
    return df
