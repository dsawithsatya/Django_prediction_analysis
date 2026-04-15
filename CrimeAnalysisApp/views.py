from django.shortcuts import render
from django.template import RequestContext
from django.contrib import messages
from django.http import HttpResponse
import os
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
from sklearn.preprocessing import MinMaxScaler
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.cluster import KMeans


global dataset, kmeans_cluster, theft_cls, rape_cls, murder_cls

sc = MinMaxScaler(feature_range = (0, 1))
le1 = LabelEncoder()
le2 = LabelEncoder()

le3 = LabelEncoder()
le4 = LabelEncoder()

# Initialize ML models
kmeans_cluster = KMeans(n_clusters=2, random_state=42)
theft_cls = RandomForestRegressor(random_state=42)
rape_cls = RandomForestRegressor(random_state=42)
murder_cls = RandomForestRegressor(random_state=42)

# Flag to track if models have been trained
models_trained = False

def train_all_models():
    """Automatically train all models using Dataset_2026.csv"""
    global dataset, kmeans_cluster, theft_cls, rape_cls, murder_cls, sc, le1, le2, le3, le4, models_trained
    
    try:
        # Check if already trained
        if models_trained or (hasattr(sc, 'scale_') and sc.scale_ is not None and hasattr(le1, 'classes_') and len(le1.classes_) > 0):
            models_trained = True
            return True
        
        print("Training models on Dataset.csv...")
        
        # Train clustering models (le1, le2, sc, kmeans_cluster)
        train_data = pd.read_csv("Dataset/Dataset.csv", usecols=['States/UTs','District', 'Murder', 'Rape', 'Theft', 'Dowry_Deaths', 'Year'])
        train_data.fillna(0, inplace=True)
        
        # Fit the encoders first
        le1.fit(train_data['States/UTs'].values.astype(str))
        le2.fit(train_data['District'].values.astype(str))
        
        # Encode the categorical variables - create a copy to avoid issues
        encoded_data = train_data.copy()
        encoded_data.loc[:, 'States/UTs'] = le1.transform(encoded_data['States/UTs'].astype(str))
        encoded_data.loc[:, 'District'] = le2.transform(encoded_data['District'].astype(str))
        
        # Now fit scaler on numeric data
        X_train = encoded_data.values
        sc.fit(X_train)
        X_train_scaled = sc.transform(X_train)
        kmeans_cluster.fit(X_train_scaled)
        
        # Train prediction models (le3, le4, theft_cls, murder_cls, rape_cls)
        train_data2 = pd.read_csv("Dataset/Dataset.csv", usecols=['States/UTs','District', 'Year', 'Theft', 'Murder', 'Rape'])
        train_data2.fillna(0, inplace=True)
        
        le3.fit(train_data2['States/UTs'].values.astype(str))
        le4.fit(train_data2['District'].values.astype(str))
        
        # Encode the categorical variables - create a copy to avoid issues
        encoded_data2 = train_data2.copy()
        encoded_data2.loc[:, 'States/UTs'] = le3.transform(encoded_data2['States/UTs'].astype(str))
        encoded_data2.loc[:, 'District'] = le4.transform(encoded_data2['District'].astype(str))
        
        theft_Y = encoded_data2['Theft'].values
        murder_Y = encoded_data2['Murder'].values
        rape_Y = encoded_data2['Rape'].values
        
        encoded_data2 = encoded_data2.drop(['Theft', 'Murder', 'Rape'], axis=1)
        X_train2 = encoded_data2.values
        
        theft_cls.fit(X_train2, theft_Y)
        rape_cls.fit(X_train2, rape_Y)
        murder_cls.fit(X_train2, murder_Y)
        
        models_trained = True
        print("Models trained successfully!")
        return True
    except Exception as e:
        print(f"Error training models: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def UploadDatasetAction(request):
    if request.method == 'POST':
        global dataset, kmeans_cluster, theft_cls, rape_cls, murder_cls, models_trained, sc, le1, le2, le3, le4
        myfile = request.FILES['t1']
        
        # Train all models using the dataset
        if train_all_models():
            models_trained = True
        
        # Display the dataset
        dataset = pd.read_csv("Dataset/Dataset.csv")
        dataset.fillna(0, inplace = True)
        columns = list(dataset.columns)
        strdata = '<table border=1 align=center width=100%><tr><th><font size="" color="black">'+columns[0]+'</th>'
        for i in range(1,len(columns)):
            strdata+='<th><font size="" color="black">'+columns[i]+'</th>'
        strdata += "</tr>"
        dataset = dataset.values
        for i in range(len(dataset)):
            strdata += "<tr>"
            for j in range(len(dataset[i])):
                strdata+='<td><font size="" color="black">'+str(dataset[i,j])+'</td>'
            strdata += "</tr>"
        context= {'data':strdata}            
        return render(request, 'ViewDataset.html', context)                    
    
def AdminLogin(request):
    if request.method == 'POST':
        user = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        if user == 'admin' and password == 'admin':
            context= {'data':user}            
            return render(request, 'AdminScreen.html', context)
        else:
            context= {'data':"Invalid login details"}            
            return render(request, 'Admin.html', context)            
        
def index(request):
    if request.method == 'GET':
       return render(request, 'index.html', {})

def Admin(request):
    if request.method == 'GET':
       return render(request, 'Admin.html', {})

def UploadDataset(request):
    if request.method == 'GET':
       return render(request, 'UploadDataset.html', {})


def ClusterPrediction(request):
    if request.method == 'GET':
        dataset = pd.read_csv("Dataset/Dataset.csv", usecols=['States/UTs','District', 'Year'])
        dataset.fillna(0, inplace = True)
        states = np.unique(dataset['States/UTs'].values)
        output = '<tr><td><font size="" color="black">States</b></td><td><select name="t1">'
        for i in range(len(states)):
            output += '<option value="'+states[i]+'">'+states[i]+'</option>' 
        output += "</select></td></tr>"
        output += '<tr><td><font size="" color="black">District</b></td><td><select name="t2">'
        for i in range(len(states)):
            district = dataset[dataset['States/UTs'] == states[i]]['District']
            district = district.values
            output += '<option value="'+states[i]+'"><b>--'+states[i]+'--</b></option>'
            for j in range(len(district)):
                output += '<option value="'+district[j]+'">'+district[j]+'</option>' 
        output += "</select></td></tr>"
        output += '<tr><td><font size="" color="black">Year</b></td><td><select name="t3">'
        year = np.unique(dataset['Year'].values)
        for i in range(len(year)):
            output += '<option value="'+str(year[i])+'">'+str(year[i])+'</option>'         
        output += "</select></td></tr>"
        context= {'states':output}
        return render(request, 'ClusterPrediction.html', context)

def ClusterPredictionAction(request):
    if request.method == 'POST':
        global dataset, kmeans_cluster, theft_cls, rape_cls, murder_cls, sc, le1, le2
        state = request.POST.get('t1', False)
        district = request.POST.get('t2', False)
        year = request.POST.get('t3', False)
        murder = request.POST.get('t4', False)
        rape = request.POST.get('t5', False)
        theft = request.POST.get('t6', False)
        dowry = request.POST.get('t7', False)
        
        try:
            # Automatically train models if not already trained
            if not train_all_models():
                return render(request, 'index.html', {'data': 'Error: Could not train models. Please check dataset file!'})
            
            # Convert form inputs to numeric values
            try:
                murder_val = float(murder) if murder and murder != 'False' else 0
                rape_val = float(rape) if rape and rape != 'False' else 0
                theft_val = float(theft) if theft and theft != 'False' else 0
                dowry_val = float(dowry) if dowry and dowry != 'False' else 0
                year_val = float(year) if year and year != 'False' else 0
            except ValueError:
                return render(request, 'index.html', {'data': 'Error: Please enter valid numeric values for crime numbers!'})
            
            # Now process the test data
            temp = []
            temp.append([state, district, murder_val, rape_val, theft_val, dowry_val, year_val])
            test = pd.DataFrame(temp, columns=['States/UTs','District', 'Murder', 'Rape', 'Theft', 'Dowry_Deaths', 'Year'])
            test.fillna(0, inplace = True)
            test['States/UTs'] = pd.Series(le1.transform(test['States/UTs'].astype(str)))
            test['District'] = pd.Series(le2.transform(test['District'].astype(str)))
            test = test.values
            test = sc.transform(test)
            predict = kmeans_cluster.predict(test)
            print(predict)
            output = district+" Low Crime Rate Area"
            if predict[0] == 1:
                output = district+" High Crime Rate Area"
            context= {'data':output}
            return render(request, 'index.html', context)
        except Exception as e:
            print(f"Error in ClusterPredictionAction: {str(e)}")
            context= {'data':"Error: " + str(e)}
            return render(request, 'index.html', context)    
        


def FuturePrediction(request):
    if request.method == 'GET':
        dataset = pd.read_csv("Dataset/Dataset.csv", usecols=['States/UTs','District', 'Year'])
        dataset.fillna(0, inplace = True)
        states = np.unique(dataset['States/UTs'].values)
        output = '<tr><td><font size="" color="black">States</b></td><td><select name="t1">'
        for i in range(len(states)):
            output += '<option value="'+states[i]+'">'+states[i]+'</option>' 
        output += "</select></td></tr>"
        output += '<tr><td><font size="" color="black">District</b></td><td><select name="t2">'
        for i in range(len(states)):
            district = dataset[dataset['States/UTs'] == states[i]]['District']
            district = district.values
            output += '<option value="'+states[i]+'"><b>--'+states[i]+'--</b></option>'
            for j in range(len(district)):
                output += '<option value="'+district[j]+'">'+district[j]+'</option>' 
        output += "</select></td></tr>"
        output += '<tr><td><font size="" color="black">Year</b></td><td><select name="t3">'
        # Use future prediction years 2027, 2028, 2029, 2030
        output += '<option value="2027">2027</option>'
        output += '<option value="2028">2028</option>'
        output += '<option value="2029">2029</option>'
        output += '<option value="2030">2030</option>'
        output += "</select></td></tr>"
        context= {'states':output}
        return render(request, 'FuturePrediction.html', context)


def FuturePredictionAction(request):
    if request.method == 'POST':
        global dataset, kmeans_cluster, theft_cls, rape_cls, murder_cls, le3, le4
        state = request.POST.get('t1', False)
        district = request.POST.get('t2', False)
        year = request.POST.get('t3', False)
        classify_type = request.POST.get('t4', False)
        
        try:
            # Automatically train models if not already trained
            if not train_all_models():
                return render(request, 'index.html', {'data': 'Error: Could not train models. Please check dataset file!'})
            
            # Prepare test data
            temp = []
            temp.append([state, district, year])
            test = pd.DataFrame(temp, columns=['States/UTs','District', 'Year'])
            test.fillna(0, inplace = True)
            test['States/UTs'] = pd.Series(le3.transform(test['States/UTs'].astype(str)))
            test['District'] = pd.Series(le4.transform(test['District'].astype(str)))
            test = test.values
            predict = 0
            if classify_type == "Theft":
                predict = "Future Predicted Thefts = "+str(int(theft_cls.predict(test)[0]))
            if classify_type == "Murder":
                predict = "Future Predicted Murders = "+str(int(murder_cls.predict(test)[0]))
            if classify_type == "Rape":
                predict = "Future Predicted Rapes = "+str(int(rape_cls.predict(test)[0]))    
            context= {'data':predict}
            return render(request, 'index.html', context)
        except Exception as e:
            print(f"Error in FuturePredictionAction: {str(e)}")
            context= {'data':"Error: " + str(e)}
            return render(request, 'index.html', context)    

def Analysis(request):
    if request.method == 'GET':
       return render(request, 'Analysis.html', {})

def AnalysisAction(request):
    if request.method == 'POST':
        classify_type = request.POST.get('t1', False)
        strdata = '<table border=1 align=center width=100%>'
        if classify_type == "Theft":
            strdata += '<tr><td><img src="static/analysis/theft_bar.png" height="300" width="500"/></td></tr>'
            strdata += '<tr><td><img src="static/analysis/theft_pie.png" height="300" width="500"/></td></tr>'
        if classify_type == "Murder":
            strdata += '<tr><td><img src="static/analysis/murder_bar.png" height="300" width="500"/></td></tr>'
            strdata += '<tr><td><img src="static/analysis/murder_pie.png" height="300" width="500"/></td></tr>'
        if classify_type == "Rape":
            strdata += '<tr><td><img src="static/analysis/rape_bar.png" height="300" width="500"/></td></tr>'
            strdata += '<tr><td><img src="static/analysis/rape_pie.png" height="300" width="500"/></td></tr>'    
        context= {'data':strdata}            
        return render(request, 'ViewGraphs.html', context)    





    
    
