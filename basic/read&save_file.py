import pandas as pd
# read data from csv file into a dataframe

df = pd.read_csv('data.csv', encoding='utf-8') 
#print(df)

# save  dataframe to a new csv file
data = {
    'Name': ['Alice', 'Bob', 'Charlie'],
    'Age': [25, 30, 35],
    'City': ['New York', 'Los Angeles', 'Chicago']
}                                                  
df = pd.DataFrame(data) 
df.to_csv('new_data.csv', index=False, encoding='utf-8')                                                                                                    
#print(df)

# save dataframe to a new excel file
df.to_excel('new_data.xlsx', index=False)
print(df)

# save dataframe to a new json file
df.to_json('new_data.json', orient='records', lines=True)
