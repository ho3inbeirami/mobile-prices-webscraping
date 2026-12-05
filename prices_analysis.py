from datetime import date
import pandas as pd
import data_cleaning as data
import os
import plot as plot
from PIL import Image
from send_email import email


# Define plots and results folder paths
plots = os.path.join(os.getcwd(), 'documents', 'plots')
path = os.path.join(os.getcwd(), 'documents', 'results')

# Get the list of files that start with 'all'
files = [f for f in os.listdir(path) if f.startswith('all')]

# Concatenate all the excel files into one dataframe and add a filename column
all_df = pd.concat([pd.read_excel(os.path.join(path, f)).assign(filename=f)
                    for f in files])
# Get the current date in the format 'all_YYYYMMDD'
today = date.today().strftime('all_%Y%m%d')
# Get the list of files that start with today's date
today_files = [f for f in os.listdir(path) if f.startswith(today)]
# Concatenate today's files into one dataframe and reset the index
df = pd.concat([pd.read_excel(os.path.join(path, f)).assign(filename=f)
                for f in today_files]).reset_index(drop=True)

# apply the data_cleaning function to the dataframes
df = data.cleaned_df(df)
all_df = data.cleaned_df(all_df)

# Prepare a dataframe for checking model names and ensure they are correct
check_model = df[df['brand'].isin(['Samsung', 'Xiaomi', 'Apple']
                                  )].reset_index(drop=True)
check_model = check_model[['product', 'price', 'website', 'model']]

# Filter the dataframes by price and keep only the values greater than 100000
df = df[df['price'] > 1200000]
df = df[df['clean_product'] != 'Bomidi M1']
all_df = all_df[all_df['price'] > 1200000]

# define a list of brands to use for plotting
brand_list = ['Samsung', 'iPhone', 'Xiaomi']
# get the current date in the format 'YYYY-MM-DD'
report_date = date.today().strftime('%Y-%m-%d')

# Plot the visualizations
plot.plot_price_ratio(df, brand_list)
plot.plot_lower_price_errorbar(df, brand_list)
plot.plot_product_availability(df, brand_list)
plot.plot_prices_pair_grid(df, brand_list)
plot.plot_price_difference(all_df, brand_list, date.today())
plot.price_table(df, brand_list, date.today())

# List of image files to combine
plot_files = [i for i in os.listdir(plots) if i.endswith(f'({report_date}).png')]
slide_files = [i for i in os.listdir(plots) if i.startswith('Slide')]
plot_files = plot_files + slide_files
# Define the order of categories
order = ['Slide1',
         'Price ratio Samsung', 'Price ratio Xiaomi', 'Price ratio iPhone',
         'Product availability', 'Lower price',
         'Price fluctuation hamrahtelcom',
         'Price fluctuation ewaysir',
         'Price fluctuation b2bringcom',
         'Price fluctuation technolifebusinessir',
         'Price fluctuation aasoodcom',
         'Price fluctuation technolifeir',
         'Price fluctuation kalatikcom',
         'Price fluctuation digikalacom',
         'Price pair grid',
         'Samsung price table',
         'Xiaomi price table',
         'iPhone price table',
         'Slide2']

# Sort the list based on the order of categories
sorted_files = sorted(plot_files,
                      key=lambda x: [order.index(category)
                                     for category in order if category in x])

# Open each image and append to a list
images = [Image.open(os.path.join(plots, file)).convert('RGB')
          for file in sorted_files]

# Combine images into a single PDF file
images[0].save(os.path.join(
    plots, f'Online Price Monitoring Report ({report_date}).pdf'),
    save_all=True, append_images=images[1:])

pdf_file = f'Online Price Monitoring Report ({report_date}).pdf'
"""
# Send the report as an email using email module
email(to=['b.fayyaz@hamrahtelgroup.com', 
          'am.ghassemi@hamrahtelgroup.com',
          'r.ahmadi@hamrahtelgroup.com',
          'p.alimirzai@hamrahtelgroup.com', 
          'e.alavi@hamrahtelgroup.com',
          'e.alavinasab@hamrahtelgroup.com',
          'pooria.pourhaji@gmail.com',
          'Alavim365@gmail.com',
          'alireza@reachelectronics.ae',
          'a.keyhani@hamrahtelgroup.com',
          'morteza.malekian.93@gmail.com', 
          'pooya9595@gmail.com',
          'mrghahari72@gmail.com', 
          'ali.mahdavi1511@gmail.com',
          'miladz@gmail.com',
          'kimia.najafi.23@gmail.com',
          'zahra.diale@gmail.com',
          'h.bahrami@behin.plus', 
          'a.sohani@behin.plus'],
      cc=[],
      bcc=[],
      subject=f'Online Price Monitoring Report ({report_date})',
      file=os.path.join(plots, pdf_file), filetype='pdf',
      filename=f'Online Price Monitoring Report ({report_date})',
      message='Dear All,\n\n'
              'Attached you may find Online Price Monitoring Report of '
              f'{report_date}.\n\nRegards,\nBehin Hamrah Data Team')
"""
# Prepare today's raw data and attach it to an email to be sent
files = [f for f in os.listdir(path)
         if f.startswith(date.today().strftime('all_%Y%m%d'))]
today_df = pd.concat([pd.read_excel(os.path.join(path, f)) for f in files])
today_df = today_df[today_df['price'] > 400000].reset_index(drop=True)

"""
# Send the report as an email using email module
email(to=['morteza.malekian.93@gmail.com',
          'pooya9595@gmail.com',
          'mrghahari72@gmail.com',
          'ali.mahdavi1511@gmail.com', 
          'miladz@gmail.com',
          'kimia.najafi.23@gmail.com',
          'zahra.diale@gmail.com'],
      cc=[],
      bcc=['a.sohani@behin.plus'],
      subject=f'Online Price Raw Data ({report_date})',
      file=today_df, filetype='xlsx',
      filename='df',
      message='Dear All,\n\n'
              'Attached you may find the Online Price Raw Data of '
              f'{report_date}.\n\nRegards,\nBehin Hamrah Data Team')
"""
