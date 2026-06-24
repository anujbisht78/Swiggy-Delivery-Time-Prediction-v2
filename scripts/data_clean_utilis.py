import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

def change_column_names(data: pd.DataFrame):
    return (
        data.rename(str.lower,axis=1)
        .rename({
            "delivery_person_id" : "rider_id",
            "delivery_person_age": "age",
            "delivery_person_ratings": "ratings",
            "delivery_location_latitude": "delivery_latitude",
            "delivery_location_longitude": "delivery_longitude",
            "time_orderd": "order_time",
            "time_order_picked": "order_picked_time",
            "weatherconditions": "weather",
            "road_traffic_density": "traffic",
            "city": "city_type",
            "time_taken(min)": "time_taken"},axis=1)
    )
    
    
# extracting the tierrors='coerce'
def time_of_day(ser):
    time_col = pd.to_datetime(ser,errors='coerce').dt.hour

    return(
        np.select(condlist=[(ser.between(6,12,inclusive='left')),
                            (ser.between(12,17,inclusive='left')),
                            (ser.between(17,20,inclusive='left')),
                            (ser.between(20,24,inclusive='left'))],
                  choicelist=["morning","afternoon","evening","night"],
                  default="after_midnight")
    )
    
def calculate_haversine_distance(df):
    
    location_subset=df[['restaurant_latitude','restaurant_longitude','delivery_latitude','delivery_longitude']]
    
    location_columns = location_subset.columns.tolist()
    lat1 = df[location_columns[0]]
    lon1 = df[location_columns[1]]
    lat2 = df[location_columns[2]]
    lon2 = df[location_columns[3]]

    lon1, lat1, lon2, lat2 = map(np.radians, [lon1, lat1, lon2, lat2])

    dlon = lon2 - lon1
    dlat = lat2 - lat1

    a = np.sin(
        dlat / 2.0)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2.0)**2

    c = 2 * np.arcsin(np.sqrt(a))
    distance = 6371 * c

    return (
        df.assign(
            distance = distance)
    )

def clean_lat_long(data: pd.DataFrame, threshold=1.0):
    location_columns = [
        'restaurant_latitude','restaurant_longitude',
        'delivery_latitude','delivery_longitude'
    ]

    valid_cols = [col for col in location_columns if col in data.columns]
    
    data[valid_cols] = data[valid_cols].apply(
        lambda col: np.where(col < threshold, np.nan, col)
    )
    
    return data

def create_distance_type(data: pd.DataFrame):
    return(
        data
        .assign(
                distance_type = pd.cut(data["distance"],bins=[0,5,10,15,25],
                                        right=False,labels=["short","medium","long","very_long"])
    ))

    

# def clean_swiggy_data(df):
#     """
#     Cleans raw Swiggy delivery dataset and returns a processed dataframe ready for modeling.
#     Assumes external helper functions: calculate_haversine_distance(df) and time_of_day(hour).

#     Parameters:
#         df (pd.DataFrame): Raw messy dataframe

#     Returns:
#         pd.DataFrame: Cleaned dataframe
#     """
    
#     df=change_column_names(df)

#     # ------------------- Missing / invalid replacements -------------------
#     df.replace('NaN ', np.nan, inplace=True)
#     df['weather'].replace('conditions NaN', np.nan, inplace=True)

#     # ------------------- Extract city name from rider_id -------------------
#     df.insert(df.columns.get_loc('rider_id') + 1, 'city_name',
#               df['rider_id'].str.split('RES').str.get(0))

#     # ------------------- Remove invalid rows & fix dtypes -------------------
#     df = df[df['age'] != '15']
#     df = df[df['ratings'] != '6']

#     df['age'] = df['age'].astype(float)
#     df['ratings'] = df['ratings'].astype(float)

#     # ------------------- Fix coordinate values -------------------
#     df['restaurant_latitude']=df['restaurant_latitude'].abs()
#     df['restaurant_longitude']=df['restaurant_longitude'].abs()
#     df['delivery_latitude']=df['delivery_latitude'].abs()
#     df['delivery_longitude']=df['delivery_longitude'].abs()
    
#     df=clean_lat_long(df)

#     # ------------------- Distance calculation & reposition -------------------
#     df = calculate_haversine_distance(df)
#     df.insert(9, 'distance', df.pop('distance'))

#     # ------------------- Datetime conversion and feature extraction -------------------
#     df['order_date'] = pd.to_datetime(df['order_date'], dayfirst=True)
#     df.insert(df.columns.get_loc('order_date') + 1, 'order_day', df['order_date'].dt.day)
#     df.insert(df.columns.get_loc('order_date') + 2, 'order_month', df['order_date'].dt.month)
#     df.insert(df.columns.get_loc('order_date') + 3, 'order_day_of_week', df['order_date'].dt.day_name().str.lower())
#     df.insert(df.columns.get_loc('order_date') + 4, 'is_weekend',
#               df['order_date'].dt.day_name().isin(['Saturday', 'Sunday']).astype(int))

#     df['order_time'] = pd.to_datetime(df['order_time'], errors='coerce')
#     df['order_picked_time'] = pd.to_datetime(df['order_picked_time'], errors='coerce')

#     df.insert(df.columns.get_loc('order_picked_time') + 1, 'pickup_time_mins',
#               (df['order_picked_time'] - df['order_time']).dt.seconds / 60)

#     df.insert(df.columns.get_loc('order_picked_time') + 2, 'order_time_hour',
#               df['order_time'].dt.hour)

#     df.insert(df.columns.get_loc('order_picked_time') + 3, 'order_time_of_day',
#               df['order_time_hour'].pipe(time_of_day))

#     # ------------------- String cleaning -------------------
#     df['weather'] = df['weather'].str.split('conditions').str.get(1).str.lower()
#     df['traffic'] = df['traffic'].str.strip().str.lower()
#     df['type_of_order'] = df['type_of_order'].str.lower().str.strip()
#     df['type_of_vehicle'] = df['type_of_vehicle'].str.strip()
#     df['multiple_deliveries'] = df['multiple_deliveries'].astype(float)
#     df['festival'] = df['festival'].str.lower()
#     df['city_type'] = df['city_type'].str.strip().str.lower()

#     # ------------------- Target column cleaning -------------------
#     df['time_taken'] = df['time_taken'].str.extract(r'(\d+)').astype(int)

#     # ------------------- Drop unwanted columns -------------------
#     drop_cols = ['id', 'order_time', 'order_picked_time']
#     df.drop(columns=drop_cols, inplace=True, errors='ignore')

#     df.to_csv('cleaned_swiggy_data.csv',index=False)
    
#     return df 

def clean_swiggy_data(df):
    """
    Cleans raw Swiggy delivery dataset and returns a processed dataframe ready for modeling.
    Assumes external helper functions: calculate_haversine_distance(df) and time_of_day(hour).

    Parameters:
        df (pd.DataFrame): Raw messy dataframe

    Returns:
        pd.DataFrame: Cleaned dataframe
    """
    df=change_column_names(df)
    
    # ------------------- Missing / invalid replacements -------------------
    df.replace('NaN ', np.nan, inplace=True)
    df['weather'].replace('conditions NaN', np.nan, inplace=True)

    # ------------------- Extract city name from rider_id -------------------
    df.insert(df.columns.get_loc('rider_id') + 1, 'city_name',
              df['rider_id'].str.split('RES').str.get(0))

    # ------------------- Remove invalid rows & fix dtypes -------------------
    df = df[df['age'] != '15']
    df = df[df['ratings'] != '6']

    df['age'] = df['age'].astype(float)
    df['ratings'] = df['ratings'].astype(float)

    # ------------------- Fix coordinate values -------------------
    coord_cols = ['restaurant_latitude','restaurant_longitude',
                  'delivery_latitude','delivery_longitude']
    df[coord_cols] = df[coord_cols].abs()
    df=clean_lat_long(df)
    
    # return df.info()

    # ------------------- Distance calculation & reposition -------------------
    df = calculate_haversine_distance(df)
    df.insert(9, 'distance', df.pop('distance'))
    
    df=create_distance_type(df)
    df.insert(10, 'distance_type', df.pop('distance_type'))

    # ------------------- Datetime conversion and feature extraction -------------------
    df['order_date'] = pd.to_datetime(df['order_date'], dayfirst=True)
    df.insert(df.columns.get_loc('order_date') + 1, 'order_day', df['order_date'].dt.day)
    df.insert(df.columns.get_loc('order_date') + 2, 'order_month', df['order_date'].dt.month)
    df.insert(df.columns.get_loc('order_date') + 3, 'order_day_of_week', df['order_date'].dt.day_name().str.lower())
    df.insert(df.columns.get_loc('order_date') + 4, 'is_weekend',
              df['order_date'].dt.day_name().isin(['Saturday', 'Sunday']).astype(int))

    df['order_time'] = pd.to_datetime(df['order_time'], errors='coerce')
    df['order_picked_time'] = pd.to_datetime(df['order_picked_time'], errors='coerce')

    df.insert(df.columns.get_loc('order_picked_time') + 1, 'pickup_time_mins',
              (df['order_picked_time'] - df['order_time']).dt.seconds / 60)

    df.insert(df.columns.get_loc('order_picked_time') + 2, 'order_time_hour',
              df['order_time'].dt.hour)

    df.insert(df.columns.get_loc('order_picked_time') + 3, 'order_time_of_day',
              df['order_time_hour'].pipe(time_of_day))

    # ------------------- String cleaning -------------------
    df['weather'] = df['weather'].str.split('conditions').str.get(1).str.lower()
    df['traffic'] = df['traffic'].str.strip().str.lower()
    df['type_of_order'] = df['type_of_order'].str.lower().str.strip()
    df['type_of_vehicle'] = df['type_of_vehicle'].str.strip()
    df['multiple_deliveries'] = df['multiple_deliveries'].astype(float)
    df['festival'] = df['festival'].str.lower()
    df['city_type'] = df['city_type'].str.strip().str.lower()

    # ------------------- Target column cleaning -------------------
    df['time_taken'] = df['time_taken'].str.extract(r'(\d+)').astype(int)

    # ------------------- Drop unwanted columns -------------------
    drop_cols = ['id', 'order_time', 'order_picked_time']
    df.drop(columns=drop_cols, inplace=True, errors='ignore')
    print(df.info())

    return df.to_csv('swiggy data/cleaned_swiggy_data.csv',index=False)


if __name__=='__main__':
    
    # data_path
    data_path='swiggy data/swiggy.csv'
    df=pd.read_csv(data_path)
    clean_swiggy_data(df)
    print('Cleaned Swiggy Data Loaded Successfully')
    
    