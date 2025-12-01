# -*- coding: utf-8 -*-
"""
Created on Tue Aug 29 19:18:05 2023

@author: basbr
"""

import numpy as np
import pandas as pd
import time
import matplotlib.pyplot as plt

from Classes import Student, School
from Algorithms import DeferredAcceptance, Boston, TopTradingCycles, IntegerLinearProgram

# auxiliary functions
def processPrefs(text):
    line = text.strip(' []')

    x = line.split()

    for i in range(len(x)):
        x[i] = int(x[i])

    return x

# data inspection
def processBlock(title, text):
    lines = text.split('\n')
    ids = []
    names = []
    data = []

    n = len(lines)

    for i in range(1, n-1):     # disregard first and final element, these are extra
        line = lines[i].strip('<>')
        elems = line.split(',')

        ids.append(elems[0])
        names.append(elems[1])

        if title == 'Students':
            date = processPrefs(elems[2])
            data.append(date)
        elif title == 'Topics':
            a = int(elems[2])
            b = int(elems[3])
            date = [a, b]
            data.append(date)
        elif title == 'Supervisors':
            date = int(elems[2])
            data.append(date)

    return ids, names, data

def preProcess(text):
    dfs = []
    titles = []
    data = []
    blocks = text.split(';')

    for block in blocks:
        x = block.split('=')

        if len(x) > 1:
            titles.append(x[0].strip())
            y = x[1].strip('{}',)
            data.append(y)

    for (title, date) in zip(titles, data):
        ids, names, clean_data = processBlock(title, date)

        df = pd.DataFrame((names, clean_data), index=[
                          'name', 'info']).transpose()
        dfs.append(df)

    return dfs[0], dfs[1], dfs[2]    


def findPopularity(students):
    m = len(students)                       # number of students
    n = len(students.iloc[0].loc['info'])   # number of topics
    
    topics = []
    
    for i in range(n):
        topics.append(0)
        
        for j in range(m):
            student = students.iloc[j]
            pref = student.loc['info'][i]
            
            if pref != 0:
                topics[i] += 1
        
    return topics   

def orderPopularTopics(students):
    order_list = []         # list to store topics in ascending order of popularity
    len_per_cat = []        # list to track the amount of topics by how many times they were chosen (from 0 to m)
    
    topics = findPopularity(students) 
    m = max(topics)
    n = len(topics)
    
    for i in range(m):
        order_level = []                        # list to store all topics that were listed i times
        
        for j in range(n):    
            if topics[j] == i:
                order_level.append(j+1)
                
        np.random.shuffle(order_level)          # shuffle the list to prevent early topics to always stay in front
        len_per_cat.append(len(order_level))    # add number of topics that were chosen i times
        
        # add topics to final order
        for topic in order_level:
            order_list.append(topic)

    return order_list, len_per_cat

def deletePopularTopics(students):    
    n = len(students)
    
    order, len_per_cat = orderPopularTopics(students)
    
    m = len(len_per_cat)
    num_topics = 0
    
    for i in range(m):
        num_topics += len_per_cat[i]
        
        if num_topics >= n:
            break

    return order[:num_topics]  

def randomlyOrderMultiple(pref_list, rank):
    res = []
    n = len(pref_list)
    
    for i in range(n):
        pref = pref_list[i]
        
        if pref == rank:
            res.append(i+1)
        
    np.random.shuffle(res)

    return res

def orderMultiplePrefs(pref_list, check, num=3):
    res = []
    
    for i in range(num):
        if check[i] > 1:
            ordered_prefs = randomlyOrderMultiple(pref_list, i+1)
            
            for pref in ordered_prefs:
                res.append(pref)
        elif check[i] == 1:
            for j in range(len(pref_list)):
                pref = pref_list[j]
                if pref == i+1:
                    res.append(pref)

    return res
       
def completePrefs(pref_list, check, available_topics, students):
    random_prefs = available_topics.copy()
    np.random.shuffle(random_prefs)
    
    if sum(check) == 0:                 # no preferences were given
        return random_prefs[:3]
    elif max(check) == 1:               # no rank was noted multiple times
        prefs = getPrefs(pref_list)
    else:                               # multiple topics were given the same rank (e.g., multiple first choices)
        prefs = orderMultiplePrefs(pref_list, check)
    
    # add missing preferences
    while len(prefs) < 3:
        p = random_prefs.pop(0)
        if p not in prefs:
            prefs.append(p)
    
    return prefs  

def selectPrefs(pref_list, check):
    if max(check) == 1:
        prefs = getPrefs(pref_list)
    else:
        prefs = orderMultiplePrefs(pref_list, check)[:3]
    
    return prefs

def fixPrefs(pref_list, check, available_topics, students):    
    # first, we try to find out what the problem is and then we fix each problem accordingly
    if sum(check) < 3:      # student did not give enough preferences
        prefs = completePrefs(pref_list, check, available_topics, students)
    else:                   # student either gave too many preferences or gave enough preferences, but did not order them correctly
        prefs = selectPrefs(pref_list, check)           
    
    return prefs

def getPrefs(pref_list, num=3):
    prefs = []
    n = len(pref_list)
    
    for i in range(num):        
        for j in range(n):
            pref = pref_list[j]
            
            if pref == i+1:
                prefs.append(j+1)
    
    return prefs

def checkPrefs(pref_list, n):
    check =[0]
    for i in range(n):
        check.append(0)
    
    for pref in pref_list:
        if pref > 0:
            if pref <= n:
                check[pref-1] += 1
            else:                   # wrong rank given
                check[-1] += 1
    
    return check

def initStudents(students, n_rank, available_topics):
    student_list = []
    n = len(students)

    for i in range(n):
        student = students.iloc[i]
        name = student['name'].strip().strip('"')
        pref_list = student.loc['info']

        # check if student filled out their preferences correctly and find their top 3 accordingly
        check = checkPrefs(pref_list, n_rank)
        
        if check[0]==1 and check[1]==1 and check[2]==1 and check[3]==0:     # student filled out their preferences correctly
            prefs = getPrefs(pref_list)
        else:
            prefs = fixPrefs(pref_list, check, available_topics, students)        
        
        new_student = Student(name, prefs, [], 0, 0, 0)
        student_list.append(new_student)   
        
    return student_list

def initTopics(topics, student_list, tie_breaker):
    n = len(topics)
    topic_list = []
    student_names = []
        
    # create a list of student names
    for student in student_list:
        student_names.append(student.name)
    
    np.random.shuffle(student_names)            # randomly order the students
    
    for i in range(n):
        topic = topics.iloc[i]
        name = topic['name'].strip(' "')
        seats = 1
        
        if tie_breaker == 'MTB':
            np.random.shuffle(student_names)    # find a different random order for each topic
        new_topic = School(name, student_names, seats, [], [], [])
        topic_list.append(new_topic)
                
    return topic_list

def prefsAreValid(student_list):
    for student in student_list:
        unique = set(student.prefs)
        
        if len(unique) < 3:
            print(student.name, student.prefs)
            return False
    
    return True

def storeResults(students, topics, algorithm):
    file_name = algorithm + '.xlsx'
    sheets = ['Students', 'Topics', 'Allocation']
    
    student_names = [student.name for student in students]
    student_prefs = [student.prefs for student in students]
    topic_names = [topic.name for topic in topics]
    topic_prefs = [topic.prefs for topic in topics]
    allocation = []

    for student in students:
        if student.placed == 1:
            allocation.append(student.applied[-1].name)
        else:
            allocation.append(0)
        
    dfStudents = pd.DataFrame(student_prefs, index=student_names)
    dfTopics = pd.DataFrame(topic_prefs, index=topic_names)
    dfAllocation = pd.DataFrame(allocation, index=student_names)
    
    with pd.ExcelWriter(file_name) as writer:
        dfStudents.to_excel(writer, sheet_name=sheets[0])
        dfTopics.to_excel(writer, sheet_name=sheets[1])
        dfAllocation.to_excel(writer, sheet_name=sheets[2])
    
    print('Stored the results in the file', file_name)

def trackResults(students):
    counter = [0,0,0,0]     # counters for first, second and third choice respectively, and students that were not placed
    
    for student in students:
        if student.placed == 1:
            school = student.applied[-1].name
            for i in range(len(student.prefs)):
                if str(student.prefs[i]) == school:
                    counter[i] += 1
                    break
        else:
            counter[-1] += 1
    
    # for the ILP methods, we need to count students who were placed at schools outside their top 3
    diff = len(students) - sum(counter)
    counter[-1] += diff
    
    if sum(counter) != len(students):
        print('Seems like some students got lost in the mix')
        
    return counter

def printResults(first_choice, second_choice, third_choice, not_placed):
    n_students = first_choice[0] + second_choice[0] + third_choice[0] + not_placed[0]
    
    # let's compute the averages percentages
    first = np.mean(first_choice) / n_students
    second = np.mean(second_choice) / n_students
    third = np.mean(third_choice) / n_students
    n_placed = np.mean(not_placed) / n_students
    
    print('\nHere are the results:')
    #print('Students who got their first choice:', first_choice)
    #print('Students who got their second choice:', second_choice)
    #print('Students who got their third choice:', third_choice)
    #print('Students who did not get placed:', not_placed)
    
    print('Percentage of students placed at their first choice: %.3f' %first)
    print('Percentage of students placed at their second choice: %.3f' %second)
    print('Percentage of students placed at their third choice: %.3f' %third)
    print('Percentage of students not placed in their top 3: %.3f' %n_placed)
    
def simulate(students, topics, algorithm, tie_breaker, n, n_rank, available_topics, weight=None):
    # create lists to store results
    first_choice = []
    second_choice = []
    third_choice = []
    not_placed = []
    
    for i in range(n):
        student_list = initStudents(students, n_rank, available_topics)
        topic_list = initTopics(topics, student_list, tie_breaker)
            
        if prefsAreValid(student_list):
            matching = algorithm(student_list, topic_list, [], [], 0, 0)
            if algorithm == IntegerLinearProgram:
                matching.run(weight)
            else:
                matching.run()
            res = trackResults(student_list)
            first_choice.append(res[0])
            second_choice.append(res[1])
            third_choice.append(res[2])
            not_placed.append(res[3])
        else:
            print('Theres a mistake in the preference generation. Please fix it and then try again.')
    
    return first_choice, second_choice, third_choice, not_placed
 
def readyForPlot(results):    
    n = 0
    for i in range(len(results)):
        n += results[i][0]
        
    first = np.mean(results[0]) / n
    second = first + np.mean(results[1]) / n
    third = second + np.mean(results[2]) / n
    not_placed = np.mean(results[3]) / n

    return first, second, third

def plotCumulativeResults(names, results):
    print('-----------------------------------------------------------------------')
    print('Cumulative Results\n')
    
    ranks = [1,2,3]
    line = ['solid', 'dotted', 'dashed', 'dashdot', 'solid', 'dotted']
    plt.figure()
    
    for i in range(len(names)):
        algorithm = names[i]
        to_plot = readyForPlot(results[i])
        plt.plot(ranks, to_plot, label=algorithm, linestyle=line[i])
        plt.grid(visible=True)
        plt.xticks(np.arange(ranks[0],ranks[-1]+1))
    
    plt.xlabel('Topic rank')
    plt.ylabel('Percentage of students placed (cumulative)')
    plt.legend()
    plt.show()
    
    for (name, res) in zip(names, results):
        print(name)
        printResults(res[0], res[1], res[2], res[3])
        print('\n')

def numericalResults(result, penalty):
    score = 0
    
    m = len(result)
    n = len(result[0])
    
    for i in range(n):
        k = 0
        for j in range(m):
            x = result[j][i]
            k += x 
            score += j*x        # add to the cost function
        score += penalty*x      # add penalty for unplaced students

    cost = score / k / n    
    
    return cost

def printNumericalResults(names, results):
    print('-----------------------------------------------------------------------')
    print('Numerical Results\n')
    penalties = [1,3,5]
    
    for penalty in penalties:
        print('With a penalty of %i, we get a cost of:' %penalty)
        for (name, res) in zip(names, results):
            print(name)
            cost = numericalResults(res, penalty)
            print('%.3f' %cost)
            print('\n')

def executeTraditional(names, algs, pref_handler, topics, students, n, n_rank):
    results = []        # list to store the results
    
    # print some stuff so we can keep track of the process
    print('Running the simulation for the following algorithms:', names)
    print('With preference policy:', pref_handler)
    
    for index in range(len(names)):
        start = time.time()
        
        name = names[index]
        print(name)
        
        # check which schools/topics should be given to students who handid in incorrect preferences
        if 'Random' in pref_handler:
            available_topics = list(range(1,len(topics)+1))
        elif 'Unpopular' in pref_handler:
            available_topics = deletePopularTopics(students)            
        else:
            print('Something went wrong with specifying how to handle incomplete preferences:', pref_handler)
        
        # set the tie breaker
        if 'STB' in name:
            tie_breaker = 'STB'
        else:
            tie_breaker = 'MTB'
            
        data = simulate(students, topics, algs[index], tie_breaker, n, n_rank, available_topics)
    
        duration = time.time() - start
        print('\nThe simulation took %.3f seconds\n\n' %duration)
        
        results.append(data)
    
    plotCumulativeResults(names, results)
    printNumericalResults(names, results)

def executeILP(names, pref_handler, topics, students, n, n_rank):
    alg = IntegerLinearProgram
        
    results = []        # list to store the results
    
    # print some stuff so we can keep track of the process
    print('Running the simulation Integer Linear Programming')
    print('With preference policy:', pref_handler)
    print('Weight:')
    
    for index in range(len(names)):
        start = time.time()
        
        name = names[index]
        print(name)
        
        # check which schools/topics should be given to students who handid in incorrect preferences
        if 'Random' in pref_handler:
            available_topics = list(range(1,len(topics)+1))
        elif 'Unpopular' in pref_handler:
            available_topics = deletePopularTopics(students)            
        else:
            print('Something went wrong with specifying how to handle incomplete preferences:', pref_handler)
         
        # set the tie breaker
        if 'STB' in name:
            tie_breaker = 'STB'
        else:
            tie_breaker = 'MTB'
        
        w = name.split('=')[-1]
        weight = float(w)
                    
        data = simulate(students, topics, alg, tie_breaker, n, n_rank, available_topics, weight)
    
        duration = time.time() - start
        print('\nThe simulation took %.3f seconds\n\n' %duration)
        
        results.append(data)
    
    plotCumulativeResults(names, results)
    printNumericalResults(names, results)
        
def main():
    n = 1000            # amount of simulations to run
    n_rank = 3          # number of schools/topics the students need to rank
    
    # read and process the data
    file = 'Assignment TSCM.dat.txt'
        
    f = open(file)
    supervisors, topics, students = preProcess(f.read())
    f.close()
    
    # lists of different algorithms and properties to run the simulations over
    trad_names = ['Boston-STB', 'Boston-MTB', 'DA-STB', 'DA-MTB', 'TTC']
    trad_algs = [Boston, Boston, DeferredAcceptance, DeferredAcceptance, TopTradingCycles]
    
    ILP_names = ['ILP-STB w=1.0', 'ILP-MTB w=1.0', 'ILP-STB w=0.75', 'ILP-MTB w=0.75', 'ILP-STB w=0.5', 'ILP-MTB w=0.5']
    
    pref_handlers = ['Random preference assignment', 'Unpopular preference assignment']
    
    # run the simulations for the traditional algorithm
    for pref_handler in pref_handlers:
        executeTraditional(trad_names, trad_algs, pref_handler, topics, students, n, n_rank)
    
    # run the simulations for ILP
    for pref_handler in pref_handlers:
        executeILP(ILP_names, pref_handler, topics, students, n, n_rank)
    
if __name__ == "__main__":
    main()
