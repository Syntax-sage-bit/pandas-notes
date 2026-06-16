# understand data set
# identify the problems
# plan next steps
# how to read rows
#methods - head(), tail()
#head(n) - returns the first n rows of the dataframe
#tail(n) - returns the last n rows of the dataframe

import pandas as pd
df = pd.read_json('sample_data.json', orient='records', lines=True)
print(df.head(3)) # returns the first 3 rows of the dataframe
print(df.tail(2)) # returns the last 2 rows of the dataframe
print(df.head()) # returns the first 5 rows of the dataframe by default
