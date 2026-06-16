# info() gives a concise summary of the dataframe
# 1- number of rows and columns
# 2- column names, data types and memory usage
# 3- number of non-null values in each column
# 4- memory usage of the dataframe

import pandas as pd
df = pd.read_json('sample_data.json', orient='records', lines=True)
print("displaying info of the dataframe")
print(df.info()) # displays a concise summary of the dataframe