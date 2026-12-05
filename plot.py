import os
import itertools
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
from datetime import timedelta, date


all_websites = ['hamrahtel.com', 'eways.ir', 'b2bring.com',
                'technolifebusiness.ir', 'aasood.com',
                'technolife.ir', 'kalatik.com', 'digikala.com']
biz_type = {
    'hamrahtel.com': 'B2B',
    'eways.ir': 'B2B',
    'b2bring.com': 'B2B',
    'technolifebusiness.ir': 'B2B',
    'aasood.com': 'B2B',
    'technolife.ir': 'B2C',
    'kalatik.com': 'B2C',
    'digikala.com': 'B2C'
}


def plot_price_ratio(df, brand_list):
    models = df.drop_duplicates(subset=['product', 'price', 'website'],
                                keep='last')
    models = models[models['website'] == 'hamrahtel.com']['model'].tolist()
    grouped = df[(df['brand'].isin(brand_list)) & (df['model'].isin(models))]
    grouped = grouped[['model', 'brand', 'website', 'price']].groupby(
        ['model', 'brand', 'website'], as_index=False
    ).agg(count=('model', 'count'), mean_price=('price', 'mean'))
    # Get the price of hamrahtel.com for each model
    hamrahtel_prices = grouped[grouped['website'] == 'hamrahtel.com'][
        ['model', 'mean_price']].rename(
        columns={'mean_price': 'hamrahtel_price'})
    # Merge the hamrahtel prices with the original dataframe
    grouped = grouped.merge(hamrahtel_prices, on='model')
    # Divide the prices by the price of hamrahtel.com
    grouped['price_ratio'] = grouped['mean_price'] / grouped['hamrahtel_price']
    avg_per_brand = grouped[['brand', 'website', 'price_ratio']].groupby(
        ['brand', 'website'], as_index=False
    ).agg(avg_ratio=('price_ratio', 'mean'))
    for brand in brand_list:
        brand_df = avg_per_brand[avg_per_brand['brand'] == brand]
        if brand_df.empty:
            # Plot an empty figure
            fig, ax = plt.subplots(figsize=(8, 6))
            # Add text at the center of the axes
            plt.text(0.5, 0.5, f'Hamrahtel has no {brand} available',
                     horizontalalignment='center',
                     verticalalignment='center', fontsize=15)
            # Hide the x- and y-axis labels and ticks
            ax.set_xlabel('')
            ax.set_ylabel('')
            ax.set_xticks([])
            ax.set_yticks([])
            plt.title(f'Price ratio of "{brand}"\n'
                      f'Minimum price of different websites '
                      f'vs. Hamrahtel, {date.today()}',
                      loc='left', fontweight='bold')
        else:
            websites = brand_df['website'].tolist()
            all_web = all_websites.copy()
            diff = [x for x in all_web if x not in websites]
            for item in diff:
                all_web.remove(item)
            brand_df = brand_df.set_index('website', drop=False)
            brand_df = brand_df.reindex(all_web)
            colors = ['#006777', '#9FE2BF', '#9FE2BF', '#9FE2BF', '#9FE2BF',
                      '#9FE2BF', '#9FE2BF', '#9FE2BF']
            ax = brand_df.plot.bar(x="website", y="avg_ratio", figsize=(8, 6),
                                   rot=0, legend=False, color=colors)
            plt.ylim((min(brand_df['avg_ratio']) * .95,
                      max(brand_df['avg_ratio']) * 1.02))
            ax.axhline(y=1, color='red', linestyle='dashdot')
            ax.bar_label(ax.containers[0], fmt='%.2f', label_type='edge')
            plt.title(f'Price ratio of "{brand}"\n'
                      f'Minimum price of different websites '
                      f'vs. Hamrahtel, {date.today()}',
                      loc='left', fontweight='bold')
            ax.set_xlabel('')

            # Remove .com and .ir from websites for xtick labels
            xticklabels = ax.get_xticklabels()
            xticklabels_list = [label.get_text().strip('.comir')
                                for label in xticklabels]
            xticklabels_list = ['technolifebiz' if x == 'technolifebusiness'
                                else x for x in xticklabels_list]

            plt.xticks(np.arange(len(xticklabels_list)), xticklabels_list)
            # Add biz type labels on bars
            xpos = 0
            for i in all_web:
                plt.text(xpos, (min(brand_df['avg_ratio']) * .95) + 0.01,
                         biz_type.get(i), color='black',
                         ha='center', va='center')
                xpos += 1

        filename = os.path.join(os.getcwd(), 'documents', 'plots',
                                f'Price ratio {brand} ({date.today()})')
        plt.savefig(filename, dpi=300)
        plt.show()


def plot_lower_prices(df, brand_list):
    models = df[df['website'] == 'hamrahtel.com']['model'].tolist()
    grouped = df[(df['brand'].isin(brand_list)) & (df['model'].isin(models))]
    grouped = grouped[['model', 'brand', 'website', 'price']].groupby(
        ['model', 'brand', 'website'], as_index=False
    ).agg(count=('model', 'count'), min_price=('price', 'min'))
    # Get the price of hamrahtel.com for each model
    hamrahtel_prices = grouped[grouped['website'] == 'hamrahtel.com'][
        ['model', 'min_price']].rename(
        columns={'min_price': 'hamrahtel_price'})
    # Merge the hamrahtel prices with the original dataframe
    grouped = grouped.merge(hamrahtel_prices, on='model')
    # Divide the prices by the price of hamrahtel.com
    grouped['price_ratio'] = grouped['min_price'] / grouped['hamrahtel_price']
    grouped_model = grouped[['model', 'price_ratio']].groupby(
        ['model'], as_index=False
    ).agg(min_ratio=('price_ratio', 'min'))
    model_list = grouped_model.sort_values('min_ratio').head(5)[
        'model'].tolist()
    for model in model_list:
        model_df = grouped[grouped['model'] == model]
        websites = model_df['website'].tolist()
        all_web = all_websites.copy()
        diff = [x for x in all_web if x not in websites]
        for item in diff:
            all_web.remove(item)
        model_df = model_df.set_index('website', drop=False)
        model_df = model_df.reindex(all_web)
        # Find the website with the lowest price
        min_price_website = model_df[
            model_df['min_price'] == min(model_df['min_price'])][
            'website'].iloc[0]
        # Create a list of colors for each website
        colors = ['#006777', '#9FE2BF', '#9FE2BF', '#9FE2BF', '#9FE2BF',
                  '#9FE2BF']
        color_index = all_web.index(min_price_website)
        colors[color_index] = '#F88379'
        ax = model_df.plot.bar(x="website", y="min_price", figsize=(8, 6),
                               rot=30, legend=False, color=colors)
        plt.ylim((min(model_df['min_price']) * .85,
                  max(model_df['min_price']) * 1.15))
        ax.axhline(y=1, color='red', linestyle='dashdot')
        fmt = '{x:,.0f}'
        tick = mtick.StrMethodFormatter(fmt)
        ax.bar_label(ax.containers[0], fmt=tick, label_type='edge')
        plt.title(f'Price of "{model}", {date.today()}\n'
                  f'Comparing the lowest price of different models '
                  f'to Hamrahtel',
                  loc='left', fontweight='bold')
        ax.set_xlabel('')
        # Add biz type labels on bars
        xpos = 0
        for i in all_web:
            plt.text(xpos, (min(model_df['min_price']) * .95) * 1.01,
                     biz_type.get(i), color='black',
                     ha='center', va='center')
            xpos += 1
        filename = os.path.join(os.getcwd(), 'documents', 'plots',
                                f'Lower price {model} ({date.today()})')
        plt.savefig(filename, dpi=300)
        plt.show()


def plot_product_availability(df, brand_list):
    model_count = df[df['brand'].isin(brand_list)]
    model_count = model_count[['model', 'brand', 'website']].groupby(
        ['model', 'brand', 'website'], as_index=False
    ).agg(model_count=('model', 'count'))
    model_count = model_count.groupby(['website', 'brand'], as_index=False
    ).agg(model_count=('model', 'count'))
    # Use itertools.product to generate all combinations of websites and brands
    product = itertools.product(all_websites, brand_list)
    # Create a dataframe from the product and assign column names
    product = pd.DataFrame(product, columns=["website", "brand"])
    model_count = pd.merge(product, model_count, on=['website', 'brand'],
                           how='left')
    df_pivot = pd.pivot_table(model_count, index='website', columns='brand',
                              values='model_count')
    df_pivot = df_pivot.reindex(all_websites)
    ax = df_pivot.plot.bar(stacked=True, rot=0, figsize=(8, 6))
    ax.bar_label(ax.containers[0], label_type='center')
    ax.bar_label(ax.containers[1], label_type='center')
    ax.bar_label(ax.containers[2], label_type='center')
    ax.set_ylabel('Count of product')
    ax.set_xlabel('')
    ax.set_title(f'Product availability of different brands\n{date.today()}',
                 loc='left',
                 fontweight='bold')
    plt.legend(title='')
    # Remove .com and .ir from websites for xtick labels
    xticklabels = ax.get_xticklabels()
    xticklabels_list = [label.get_text().strip('.comir')
                        for label in xticklabels]
    xticklabels_list = ['technolifebiz' if x == 'technolifebusiness'
                        else x for x in xticklabels_list]

    plt.xticks(np.arange(len(xticklabels_list)), xticklabels_list)

    filename = os.path.join(os.getcwd(), 'documents', 'plots',
                            f'Product availability ({date.today()})')
    plt.savefig(filename, dpi=300)
    plt.show()


def plot_prices_pair_grid(df, brand_list):
    models = df[df['website'] == 'hamrahtel.com']['model'].tolist()
    grouped = df[(df['brand'].isin(brand_list)) & (df['model'].isin(models))]
    grouped = grouped[['model', 'brand', 'website', 'price']].groupby(
        ['model', 'brand', 'website'], as_index=False
    ).agg(count=('model', 'count'), mean_price=('price', 'mean'))
    # Get the price of hamrahtel.com for each model
    hamrahtel_prices = grouped[grouped['website'] == 'hamrahtel.com'][
        ['model', 'mean_price']].rename(
        columns={'mean_price': 'hamrahtel_price'})
    # Merge the hamrahtel prices with the original dataframe
    grouped = grouped.merge(hamrahtel_prices, on='model')
    # Divide the prices by the price of hamrahtel.com
    grouped['price_ratio'] = grouped['mean_price'] / grouped['hamrahtel_price']
    model_price = grouped[['brand', 'model', 'mean_price']].groupby(
        ['model', 'brand'], as_index=False
    ).agg(mean_price=('mean_price', 'min'), max_price=('mean_price', 'max'))
    model_price = model_price.merge(hamrahtel_prices, on='model')
    # Put 'model' and 'brand' back into the columns
    model_price = model_price.reset_index()
    model_price['position'] = model_price['hamrahtel_price'] / model_price[
        'max_price']
    # Make the PairGrid
    g = sns.PairGrid(model_price.sort_values("position", ascending=False),
                     x_vars=model_price.columns[-1], y_vars=["model"],
                     height=10, aspect=0.7)
    # Draw a dot plot using the stripplot function
    g.map(sns.stripplot, size=8, orient="h", jitter=False, color="#006777",
          linewidth=1, edgecolor="w")

    for ax in g.axes.flat:
        for i in range(len(model_price)):
            # Get the x and y location of each dot and corresponding labels
            x = model_price.iloc[i]['position']
            y = model_price.iloc[i]['model']
            label = f"{model_price.iloc[i]['position']:.2f}"
            ax.text(x, y, label, fontsize=8, ha='left')
    # Use the same x-axis limits on all columns and add better labels
    g.set(xlim=(.75, 1), xlabel="", ylabel="")
    # Use semantically meaningful titles for the columns
    titles = [f"Hamrahtel price position, {date.today()}\n"
              f"1 = Highest price among all websites"]
    for ax, title in zip(g.axes.flat, titles):
        # Set a different title for each axes
        ax.set(title=title)
        # Make the grid horizontal instead of vertical
        ax.xaxis.grid(False)
        ax.yaxis.grid(True)
    sns.despine(left=True, bottom=True)
    plt.subplots_adjust(left=0.5, right=0.8, top=0.95, bottom=0.05)
    filename = os.path.join(os.getcwd(), 'documents', 'plots',
                            f'Price pair grid ({date.today()})')
    plt.savefig(filename, dpi=300)
    plt.show()


def plot_price_difference(df, brand_list, report_date):
    g = df[df['brand'].isin(brand_list)]
    g = g.groupby(
        [pd.Grouper(key='timestamp', freq='D'), 'product', 'model', 'brand',
         'website']
    ).agg(price_mean=('price', 'mean'), price_min=('price', 'min'),
          price_max=('price', 'max'))
    g = g.reset_index()
    g = g.rename(columns={'timestamp': 'date'})
    g['date'] = g['date'].dt.date
    today_df = g[g['date'] == report_date]
    yesterday_df = g[g['date'] == report_date - timedelta(days=1)]
    today_df = pd.merge(today_df,
                        yesterday_df[['product', 'website', 'price_min']],
                        how='left', on=['product', 'website'],
                        suffixes=['_today', '_yesterday'])
    today_df[
        'change'] = today_df.price_min_today - today_df.price_min_yesterday
    today_df = today_df.dropna(subset=['change'])
    today_df['change'] = today_df['change'].astype(int)

    for website in all_websites:
        plot_df = today_df[today_df['website'] == website]
        if website == 'digikala.com':
            plot_df = plot_df[
                (plot_df['change'] >= 100000) | (plot_df['change'] <= -100000)]
            plot_df = plot_df.sort_values(['change'])
        else:
            plot_df = plot_df[
                (plot_df['change'] >= 50000) | (plot_df['change'] <= -50000)]
            plot_df = plot_df.sort_values(['change'])
        if plot_df.empty:
            fig, ax = plt.subplots(figsize=(8, 6))
            plt.text(0.5, 0.5, f'No price fluctuation for {website}',
                     horizontalalignment='center',
                     verticalalignment='center', fontsize=15)
            ax.set_title(
                f'Price fluctuations of {website}\n{report_date} compared to '
                f'{report_date - timedelta(days=1)}',
                loc='left', fontweight='bold')
            ax.set_yticks([])
            ax.set_xticks([])
            plt.tight_layout()
            filename = os.path.join(
                os.getcwd(), 'documents', 'plots',
                f'Price fluctuation {website.replace(".", "")} '
                f'({date.today()})')
            plt.savefig(filename, dpi=300)
            plt.show()
        else:
            # groupby to calculate mean of changes per model
            group = plot_df.groupby(['model']).agg(
                avg_change=('change', 'mean'))
            group = group.reset_index()
            group['avg_change'] = group['avg_change'].astype(int)
            group = group.sort_values(['avg_change'])
            x = group['model'].to_list()
            y = group['avg_change'].to_list()
            fig, ax = plt.subplots(figsize=(8, 6))
            bars = ax.bar(x, y, width=1, edgecolor="white", linewidth=0.7)
            ax.set_title(
                f'Price fluctuations of {website}\n{report_date} compared to '
                f'{report_date - timedelta(days=1)}',
                loc='left', fontweight='bold')
            fmt = '{x:,.0f}'
            tick = mtick.StrMethodFormatter(fmt)
            ax.bar_label(bars, fmt=tick, rotation=90, label_type='center')
            plt.xticks(rotation=90)
            ax.set_yticks([])
            ax.xaxis.grid(True)
            ax.set_axisbelow(True)
            plt.tight_layout()
            filename = os.path.join(os.getcwd(), 'documents', 'plots',
                                    f'Price fluctuation '
                                    f'{website.replace(".", "")} '
                                    f'({date.today()})')
            plt.savefig(filename, dpi=300)
            plt.show()


def plot_lower_price_errorbar(df, brand_list):
    models = df.drop_duplicates(subset=['product', 'price', 'website'],
                                keep='last')
    models = models[models['website'] == 'hamrahtel.com']['model'].tolist()
    grouped = df[(df['brand'].isin(brand_list)) & (df['model'].isin(models))]
    grouped = grouped[['model', 'brand', 'website', 'price']].groupby(
        ['model', 'brand', 'website'], as_index=False
    ).agg(count=('model', 'count'), min_price=('price', 'min'),
          max_price=('price', 'max'), avg_price=('price', 'mean'))
    # Get the price of hamrahtel.com for each model
    hamrahtel_prices = grouped[grouped['website'] == 'hamrahtel.com'][
        ['model', 'min_price']].rename(
        columns={'min_price': 'hamrahtel_price'})
    # Merge the hamrahtel prices with the original dataframe
    grouped = grouped.merge(hamrahtel_prices, on='model')
    # Divide the prices by the price of hamrahtel.com
    grouped['price_ratio'] = grouped['min_price'] / grouped['hamrahtel_price']
    grouped_model = grouped[['model', 'price_ratio']].groupby(
        ['model'], as_index=False
    ).agg(min_ratio=('price_ratio', 'min'))
    model_list = grouped_model.sort_values('min_ratio').head(5)[
        'model'].tolist()
    for model in model_list:
        model_df = grouped[grouped['model'] == model]
        websites = model_df['website'].tolist()
        all_web = all_websites.copy()
        diff = [x for x in all_web if x not in websites]
        for item in diff:
            all_web.remove(item)
        model_df = model_df.set_index('website', drop=False)
        model_df = model_df.reindex(all_web)
        # Find the website with the lowest price
        min_price_website = model_df[
            model_df['min_price'] == min(model_df['min_price'])][
            'website'].iloc[0]
        # Create a list of colors for each website
        colors = ['#006777', '#9FE2BF', '#9FE2BF', '#9FE2BF', '#9FE2BF',
                  '#9FE2BF', '#9FE2BF']
        color_index = all_web.index(min_price_website)
        colors[color_index] = '#F88379'

        # plot the error bars
        ax = model_df.plot(
            kind='bar', x='website', y='avg_price', figsize=(8, 6),
            yerr=[model_df['avg_price'] - model_df['min_price'],
                  model_df['max_price'] - model_df['avg_price']],
            capsize=4, rot=0, legend=False, color=colors, zorder=2)

        # set the title and labels
        plt.title(f'Price of "{model}", {date.today()}\n'
                  f'Comparing the mean price of different models '
                  f'to Hamrahtel',
                  loc='left', fontweight='bold')
        ax.set_xlabel('')
        ax.set_ylabel('')
        plt.ylim((min(model_df['min_price']) * .8,
                  max(model_df['max_price']) * 1.1))
        ax.axhline(y=model_df.loc['hamrahtel.com', 'avg_price'],
                   color='red', linestyle='dashdot', zorder=3)
        ax.yaxis.set_major_formatter('{x:,.0f}')
        y_value = model_df.loc['hamrahtel.com', 'avg_price']
        ax.text(0, y_value + 20000,
                f'{y_value:,.0f}', color='red', ha='center')
        xticklabels = ax.get_xticklabels()
        xticklabels_list = [label.get_text().strip('.comir') for label in
                            xticklabels]
        xticklabels_list = ['technolifebiz' if x == 'technolifebusiness'
                            else x for x in xticklabels_list]
        plt.xticks(np.arange(len(xticklabels_list)), xticklabels_list)
        ax.grid(axis='y', zorder=0)
        # Add biz type labels on bars
        xpos = 0
        for i in all_web:
            plt.text(xpos, (min(model_df['min_price']) * .8) * 1.05,
                     biz_type.get(i), color='black',
                     ha='center', va='center')
            xpos += 1
        filename = os.path.join(os.getcwd(), 'documents', 'plots',
                                f'Lower price {model} ({date.today()})')
        plt.savefig(filename, dpi=300)
        plt.show()


def price_range(df, brand_list):
    grouped = df[df['brand'].isin(brand_list)]
    grouped = grouped[['model', 'website', 'price']].groupby(
        ['model'], as_index=False
    ).agg(min_price=('price', 'min'),
          max_price=('price', 'max'))
    model_count = df[['model', 'website', 'product']].groupby(
        ['model', 'website'], as_index=False
    ).agg(count=('product', 'count'))
    df = pd.merge(df, grouped, on='model')
    df = pd.merge(df, model_count[['model', 'count']], on='model')
    df = df[df['count'] > 5]
    df = df[df['website'].isin(['hamrahtel.com', 'eways.ir', 'aasood.com'])]
    df = df.drop_duplicates(['model', 'website', 'price'])
    df['price_position'] = \
        (df['price'] - df['min_price']) / (df['max_price'] - df['min_price'])
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.set_theme(style="whitegrid", palette="muted")
    ax = sns.swarmplot(data=df, x="price_position", y="model", hue="website")
    ax.set(ylabel="")
    """sns.move_legend(ax, "upper left", bbox_to_anchor=(1, 1))"""
    plt.subplots_adjust(left=0.3, right=0.9, top=0.95, bottom=0.05)
    plt.show()

    filename = os.path.join(os.getcwd(), 'documents', 'plots',
                            f'Price range ({date.today()})')
    plt.savefig(filename, dpi=300)


def price_table(df, brand_list, report_date):
    # Loop over each brand in the list
    for brand in brand_list:
        # Filter the dataframe by price and brand
        d = df[df['price'] > 1000000]
        d = d[d['brand'].isin([brand])]
        # Calculate the mean price for each model, brand, and website
        mean_df = d[['model', 'brand', 'website', 'price']].groupby(
            ['model', 'brand', 'website'], as_index=False
        ).agg(mean_price=('price', 'mean'))

        # Define the column and row labels for the table
        labelc = all_websites.copy()
        labelr = sorted(list(set(mean_df['model'].to_list())))
        # Create an empty matrix to store the table values
        chars = [["" for c in range(len(labelc))] for r in range(len(labelr))]

        # Loop over each model and website combination
        for model in labelr:
            for website in labelc:
                # Find the index of the mean price in the dataframe
                i = mean_df[(mean_df['model'] == model) &
                            (mean_df['website'] == website)].index
                # If the index is empty, set the value to an empty string
                if i.empty:
                    value = ''
                # Otherwise, format the value as a comma-separated integer
                else:
                    value = int(mean_df.loc[i, 'mean_price'])
                    value = "{:,}".format(round(value / 1000))
                # Assign the value to the corresponding cell in the matrix
                row = labelr.index(model)
                col = labelc.index(website)
                chars[row][col] = value
        # Remove the brand name from the row labels
        labelr = [i.lstrip(brand).strip() for i in labelr]

        # Create a figure and an axis object for plotting
        fig, ax = plt.subplots(figsize=(8, 18))
        # Hide the axis lines and ticks
        ax.set_axis_off()
        # Create a table object with the matrix and labels
        collabels = [w.strip('.comir') for w in labelc]
        collabels = ['technolifebiz' if x == 'technolifebusiness'
                     else x for x in collabels]
        table = ax.table(
            cellText=chars,
            rowLabels=labelr,
            colLabels=collabels,
            rowColours=["palegreen"] * len(labelr),
            colColours=["palegreen"] * len(labelr),
            cellColours=[
                [".90" for c in range(len(labelc))] if r % 2 == 0
                else [".95" for c in range(len(labelc))]
                for r in range(len(labelr))],
            cellLoc='center',
            loc='upper left',
        )
        # Set the line width of each cell to 0.5
        for cell in table.get_celld().values():
            cell.set_linewidth(0.5)
        # Loop over all cells and set text alignment to center
        for key, cell in table.get_celld().items():
            cell.get_text().set_horizontalalignment('center')
            cell.get_text().set_verticalalignment('center')
        # Disable automatic font size adjustment and set it to 8 points
        table.auto_set_font_size(False)
        table.set_fontsize(8)
        # Adjust the layout to fit the figure size
        fig.tight_layout()
        # Add an annotation with the brand name and report date
        plt.annotate(f'{brand} average price table, {report_date}',
                     xy=(0.2 / fig.get_figwidth(),
                         1 - 0.3 / fig.get_figheight()),
                     xycoords='figure fraction',
                     fontweight='bold')

        # Define the filename and save the figure as an image file
        filename = os.path.join(os.getcwd(), 'documents', 'plots',
                                f'{brand} price table ({date.today()})')
        plt.savefig(filename, dpi=300)
        plt.show()
