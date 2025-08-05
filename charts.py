# File: charts.py
import matplotlib.pyplot as plt

def plot_volume_by_year(df):
    pivot = df.groupby('year')['volume'].sum()
    pivot.plot(kind='bar', title='Total Volume by Year')
    plt.xlabel('Year')
    plt.ylabel('Volume')
    plt.tight_layout()
    plt.show()
