# -*- coding: utf-8 -*-
"""
Created on Fri Jun 20 14:00:31 2025

@author: basbr
"""

import pandas as pd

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

def checkStudent(student):
    name = student.loc['name'].strip()
    prefs = student.loc['info']
    n = len(prefs)

    # set up some parameters to check what students filled out
    first = 0
    second = 0
    third = 0
    other = 0
    weird = []

    for i in range(n):
        if prefs[i] == 1:
            first += 1
        elif prefs[i] == 2:
            second += 1
        elif prefs[i] == 3:
            third += 1
        elif prefs[i] != 0:
            other += 1
            weird.append(i)

    # check what happened and return an integer to be used for classification in the checkPrefs method
    if first == 0 and second == 0 and third == 0:
        if other == 0:
            # print('Student %s did not register any preferences' %name)
            return 0
        else:
            print('Student %s did not register their preferences correctly' % name)

            for i in range(len(weird)):     # print the weird scores a student filled out
                print(prefs[weird[i]])

            return 4

    elif first > 1 or second > 1 or third > 1:
        print('Student %s picked too many topics!' %name)
        return 3
    elif first + second + third == 1:
        # print('Student %s picked only one topic' %name)
        return 1
    elif first + second + third == 2:
        # print('Student %s picked only two topics' %name)
        return 2
    else:
        print(name, prefs)
        return 'Something strange happened'


def inspectPrefs(students):
    m = 0
    n = len(students)
    mistakes = [0, 0, 0, 0, 0]

    for i in range(n):
        student = students.iloc[i]
        prefs = student.loc['info']
        count = 0

        for pref in prefs:
            count += pref

        if count != 6:
            m += 1
            ind = checkStudent(student)
            mistakes[ind] += 1
            #print('Student %i did not register their preferences correctly.' %i)

    print('\nIn total, %i out of %i students incorrectly registered their preferences.' % (m, n))
    print('%i students did not register any preferences' % mistakes[0])
    print('%i students picked only one or two topics' %
          (mistakes[1]+mistakes[2]))
    print('%i students picked too many topics' % mistakes[3])


def checkTopics(students):
    n = len(students)
    k = len(students.iloc[0].loc['info'])
    chosen = 0

    for i in range(k):
        count = [0, 0, 0]

        for j in range(n):
            student = students.iloc[j]
            pref = student.loc['info'][i]

            if pref != 0:
                count[pref-1] += 1

        if sum(count) > 0:
            #print('Topic %i was ranked 1st %i times, 2nd %i times and 3rd %i times.' %(i+1, count[0], count[1], count[2]))
            print('Topic %i was ranked %i times.' %(i+1, (count[0]+count[1]+count[2])))
            chosen += 1

    print('\nIn total, %i out of %i topics were picked by at least one student' % (chosen, k))


def inspectData(students):
    # first, check if students correctly registered their preferences
    inspectPrefs(students)
    checkTopics(students)   # second, compute preferences per topic

def main():
    file = 'Assignment TSCM.dat.txt'

    f = open(file)
    supervisors, topics, students = preProcess(f.read())
    f.close()

    inspectData(students)
    
if __name__ == "__main__":
    main()