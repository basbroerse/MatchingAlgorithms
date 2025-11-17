# -*- coding: utf-8 -*-
"""
Created on Wed Aug 14 14:55:21 2024

@author: basbr
"""


class Student(object):
    def __init__(self, _name, _prefs, _applied=[], _placed=0, _waitlisted=0, _school=0):
        self.name = _name               # name of the student
        # student preferences (ordered list of school names)
        self.prefs = _prefs
        self.applied = _applied         # list of schools the student has applied to
        # status of placement; 1 if student has been accepted to a school, 0 otherwise
        self.placed = _placed
        # status of waitlistedness; 1 if student has been placed on a waiting list, 0 otherwise
        self.waitlisted = _waitlisted
        # school student was accepted to; 0 if student has not (yet) been accepted
        self.school = _school

    def topSchool(self, schools):
        '''
        Returns the student's favorite school out of a list of available schools. If none of the prefered schools are available, return 0
        '''

        if len(self.applied) < len(self.prefs):
            # names of schools the students has already applied to
            school_names = [school.name for school in self.applied]
            check_schools = [school.name for school in schools]
            
            #print('Student',self.name,'has applied to',school_names)
            #print('Student',self.name,'prefers:',self.prefs)
            
            for pref in self.prefs:
                #print('Check this out:', self.name)
                #print(pref)
                #for school in school_names:
                #    print(school)
                #print('\n')
                
                if str(pref) not in school_names:       # student has not yet applied to school
                    for school in schools:
                        if str(school.name) == str(pref):
                            return school
                    print('\nDid not return any school. Seems like something went wrong!', self.name, pref, self.prefs, school_names)
                #else:
                    #print('Something strange happened determining the top school')
                    #print('Student',self.name, '\nPreferences:', self.prefs, '\nApplied to:',school_names)
                    #print('Applied to a topic that is already taken!', self.name, pref)
                    #for s in school_names:
                     #   print('-->',s,type(s),str(pref),type(str(pref)))
                    #print('->',str(pref), school_names)
        else:
            #print('Student', self.name, 'was rejected everywhere!')
            #school_names = [school.name for school in self.applied]
            #print(school_names)
            return 0


class School(object):
    def __init__(self, _name, _prefs, _seats, _applicants=[], _waitlist=[], _placed=[]):
        self.name = _name               # name of the school
        # school preferences (ordered list of student names)
        self.prefs = _prefs
        self.seats = _seats             # number of seats available at school
        self.applicants = _applicants   # list of students
        self.waitlist = _waitlist       # list of students
        self.placed = _placed           # list of students

    def spots(self):
        return self.seats - len(self.placed)

    def topStudent(self, students):
        '''
        Returns the school's favorite student out of a list of available students. If none of the prefered students are available, return 0
        '''
        student_names = [student.name for student in students]

        for pref in self.prefs:
            if pref in student_names:
                for student in students:
                    if str(student.name) == str(pref):
                        return student

        return 0

    def updateWaitList(self, student):
        # if there is no one waiting, we can just add the student to the list
        if len(self.waitlist) == 0:
            self.waitlist.append(student)
            student.waitlisted = 1
        else:
            # new student's position on the preference list
            i = self.prefs.index(student.name)

            for waiter in self.waitlist:
                # waiting student's position on the preference list
                j = self.prefs.index(waiter.name)

                if i < j:                               # new student is preffered over the waiting student
                    k = self.waitlist.index(waiter)
                    self.waitlist.insert(k, student)
                    student.waitlisted = 1
                    break

            if student not in self.waitlist:            # new student was not preffered over any waiting students
                self.waitlist.append(student)

            # check length of the waiting list and reject student if necessesary
            if len(self.waitlist) > self.seats:
                reject = self.waitlist.pop(-1)
                reject.waitlisted = 0
