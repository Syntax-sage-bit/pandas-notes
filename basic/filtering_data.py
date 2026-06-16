# 1-  select rows based on a condition
# 2- select rows based on multiple conditions
# 3- filter rows
# 4- select single and  multiple columns


import pandas as pd
data = {
    'Name': ['Alice', 'Bob', 'Charlie', 'David', 'Eve', 'Frank', 'Grace', 'Heidi', 'Ivan', 'Judy'],
    'Age': [25, 30, 35, 40, 45, 50, 55, 60, 65, 70],
    'salary': [50000, 60000, 70000, 80000, 90000, 100000, 110000, 120000, 130000, 140000],
    'performance score': [3, 4, 5, 2, 1, 5, 4, 3, 2, 1]
}
# display the dataframe
df = pd.DataFrame(data)
print(df)

# select single column 
print(df['Name']) # returns a series containing the values of the 'Name' column

# select multiple columns
print(df[['Name', 'Age']]) # returns a new dataframe containing only the 'Name' and 'Age' columns

# select rows based on a single condition
print(df[df['Age'] > 40]) # returns a new dataframe containing only the rows

# select rows based on multiple conditions
print(df[(df['Age'] > 40) & (df['salary'] > 90000)]) # returns a new dataframe containing only the rows where 'Age' is greater than 40 and 'salary' is greater than 90000

# using or condition 
print(df[(df['Age'] > 40) | (df['salary'] > 90000)]) # returns a new dataframe containing only the rows where 'Age' is greater than 40 or 'salary' is greater than 90000