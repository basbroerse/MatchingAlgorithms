# -*- coding: utf-8 -*-
"""
Created on Tue Aug 20 14:20:41 2024

@author: basbr
"""
import Classes
import gurobipy as gp

class Algorithms(object):
    def __init__(self, _students=[], _schools=[], _accepted=[], _no_schools_left=[], _on_waitlist=0, _iterations=0):
        self.students = _students                   # list of students involved in the problem
        self.schools = _schools                     # list of schools involved in the problem
        self.accepted = _accepted                   # list of students who have been placed on a waiting list
        self.no_schools_left = _no_schools_left     # list of students who have been rejected by all of their preferred schools
        self.on_waitlist = _on_waitlist             # number of students who have been placed on a waiting list
        self.iterations = _iterations               # number of iterations ran  
    
    def printResults(self, n, accepted, rejected):
        print('\nThe algorithm took %i iterations' %n)
        
        for student in accepted:
            print('Student', student.name, 'was accepted to school', student.applied[-1].name)
        
        print(len(rejected), 'students were not placed')
        
        for student in rejected:
            print('Student', student.name, 'was not accepted to a school')        
    
    def placeStudent(self, student, school):
        student.placed = 1
        student.waitlisted = 0
        student.school = school
        school.placed.append(student)
        
        if school not in student.applied:
            student.applied.append(school)
    
class DeferredAcceptance(Algorithms):
    def run(self):
        while((self.on_waitlist + len(self.no_schools_left)) < len(self.students)):      
            self.iterations+=1
            self.on_waitlist = 0                            # reset waitlist counter
            
            for student in self.students:
                if student.waitlisted == 0:
                    top_school = student.topSchool(self.schools)

                    if top_school == 0:                     # the student has been rejected everywhere
                        if student not in self.no_schools_left:    
                            self.no_schools_left.append(student)
                    else:                                   # there are schools left to apply to
                        top_school.applicants.append(student)
                        student.applied.append(top_school)
            
            for school in self.schools:
                for applicant in school.applicants:
                    school.updateWaitList(applicant)
                
                school.applicants.clear()                   # clear the list of applicants
                self.on_waitlist += len(school.waitlist)    # track number of students on waitlist
        
        # place students
        for school in self.schools:
            for student in school.waitlist:
                self.placeStudent(student,school)
                self.accepted.append(student)
        
        #self.printResults(self.iterations, self.accepted, self.no_schools_left)


class Boston(Algorithms):  
    def run(self):
        # variables to track progress and results
        to_be_placed = self.students.copy()     # list of students that are not yet assigned to a school
        schools_w_spots = self.schools.copy()   # list of schools that have spots available
        
        while((len(self.accepted) + len(self.no_schools_left)) < len(self.students)):   # check if we need another iteration or not
            self.iterations+=1
            
            for student in to_be_placed:            
                top_school = student.topSchool(self.schools)
                
                if top_school == 0:                     # the student has been rejected everywhere
                    self.no_schools_left.append(student)
                    to_be_placed.remove(student)
                
                else:                                   # there are schools left to apply to
                    if top_school in schools_w_spots:
                        top_school.applicants.append(student)
                        student.applied.append(top_school)
                    else:
                        print('School', top_school.name, 'had no spots left!')
            
            for school in schools_w_spots:
                if len(school.applicants) < school.spots():     # school has enough spots available to place all applicants
                    for student in school.applicants:
                        self.placeStudent(student,school)
                        self.accepted.append(student)
                        to_be_placed.remove(student)
                else:                                           # school doesn't have enough spots for all applicants
                    # set up a temporary waiting list to order students
                    for applicant in school.applicants:
                        school.updateWaitList(applicant)
                    
                    # accept students accordingly
                    for i in range(school.spots()):
                        student = school.waitlist[i]
                        
                        self.placeStudent(student,school)
                        self.accepted.append(student)
                        to_be_placed.remove(student)
                
                school.applicants.clear()       # clear the list of applicants
                school.waitlist.clear()         # clear the waitinglist

class TopTradingCycles(Algorithms):
    def point(self,node,students,schools):
        '''
        Returns the node the current node is pointing at; a school when the current node is a student, a student when the current node is a school
        '''
        if node in students:
            return node.topSchool(schools)
        elif node in schools:
            return node.topStudent(students)
        else:
            print('Something went wrong! Found a node that is neither a student nor a school.')
    
    def walk(self,path,node,students,schools):
        '''
        Returns a path over the nodes (students and schools) that ends in a cycle
        '''
        if node in path:        # there is a cycle
            path.append(node)
            return path
        else:                   # no cycle yet
            path.append(node)
            next_node = self.point(node,students,schools)
            return self.walk(path,next_node,students,schools)
    
    def deleteTail(self,path):
        '''
        Returns only the cycle part of a path
        '''
        path.reverse()      # reverse the path so we have the cycle at the start
        cycle = []
        
        for node in path:
            if node in cycle:
                cycle.append(node)
                return cycle
            else:
                cycle.append(node)
        
        return cycle
    
    def sameCycles(self,x,y):
        '''
        Checks if two cycles are the same (but with different starting points)
        '''
        m = len(x)
        n = len(y)

        if m != n:              # different length, so they are not the same
            return False
        else:
            k = int(n/2 - 1)    # number of steps needed to compare the cycles
            
            for i in range(k):  
                # move the first two elements of y to the back of the list and compare to x
                a = y.pop(0)
                y.append(a) 
                
                b = y.pop(0)
                y.append(b)
            
                if x == y:
                    return True
        
        return False
    
    def findCycles(self,students,schools):
        '''
        Returns a list of unique cycles found in this iteration of the algorithms
        '''
        cycles = []
        unique_cycles = []
            
        # for each student, create a path until we find a cycle
        for student in students:
            start = [student]
            school = student.topSchool(schools)
            
            path = self.walk(start,school,students,schools)
            cycle = self.deleteTail(path)
            cycles.append(cycle)    
            
        # make sure each cycle starts with a student and ends with a school
        # this makes it easier to work with the cycle later, but also allows us to compare cycles to each other that were found from different starting points
        # note that cycles start and finish with the same node, i.e. if the list starts with student A, it finishes with student A as well
        for cycle in cycles:
            firstNode = cycle[0]
            
            if type(firstNode) == Classes.Student:
                cycle.pop(-1)
            elif type(firstNode) == Classes.School:
                cycle.pop(0)
            else:
                print('Found an unfamiliar object in our cycle', type(firstNode))
        
        for cycle in cycles:
            if cycle not in unique_cycles:
                cycle_is_same = False
                
                for un_cy in unique_cycles:
                    if self.sameCycles(cycle, un_cy):
                        cycle_is_same = True
                        break
                
                if not cycle_is_same:
                    unique_cycles.append(cycle)
         
        return unique_cycles
    
    def checkForSpots(self, student, schools, schools_w_spots):
        '''
        Checks if the student's top school still has spots available
        If not, returns the new favorite school
        '''
        top_school = student.topSchool(schools)
        
        if top_school == 0 or top_school in schools_w_spots:    # student has either been rejected everywhere or wants to apply to a school that has spots left
            return top_school
        elif top_school not in schools_w_spots:
            student.applied.append(top_school)                  # track student's application so we can move on to the next school on their list
            new_school = self.checkForSpots(student, schools, schools_w_spots)
            return new_school
        else:
            print('Looks like you forgot to take a scenario into account!')
    
    def run(self):                
        # variables to track progress and results
        to_be_placed = self.students.copy()     # list of students that are not yet assigned to a school
        schools_w_spots = self.schools.copy()   # list of schools that have spots available
                
        while((len(self.accepted) + len(self.no_schools_left)) < len(self.students)):
            self.iterations+=1
            
            cycles = self.findCycles(to_be_placed,schools_w_spots)

            for cycle in cycles:
                n = len(cycle)
                
                for i in range(0,n,2):
                    student = cycle[i]
                    school = cycle[i-1]
                    
                    self.placeStudent(student,school)
                    self.accepted.append(student)
                    to_be_placed.remove(student)
        
            # check if schools still have spots left
            for school in schools_w_spots:
                if school.spots() < 1:
                    schools_w_spots.remove(school)
            
            # for each student, check if their prefered schools still have spots left
            # if not: store them in a list so we can remove them afterwards
            to_be_removed = []
            for student in to_be_placed:
                top_school = self.checkForSpots(student, self.schools, schools_w_spots)
                
                # if they have no available schools left, store them in a list so we can remove them from the algorithm afterwards
                if top_school == 0:
                    to_be_removed.append(student)
            
            # remove the students from the algorithm
            for student in to_be_removed:
                self.no_schools_left.append(student)
                to_be_placed.remove(student)
                         
class IntegerLinearProgram(Algorithms):
    def addConstraints(self,m,x,students,schools):
        '''
        Adds constraints to the ILP and returns the updated model
        '''
        
        n = len(students)
        k = len(schools)
        
        assign = 1          # number of schools/topics students should be assigned to
        
        # first, make sure each students is assigned to the proper amount of schools (usually 1)
        for i in range(n):
            s = sum(x[i,j] for j in range(k))
            m.addConstr(s == assign)

        # second, make sure each school's seat number is respected    
        for i in range(k):
            school = schools[i]
            seats = school.seats
            t = sum(x[j,i] for j in range(n))
            m.addConstr(t <= seats)
        
        return m
    
    def addCosts(self,students,schools,outside_prefs,w):
        '''
        Returns the cost matrix needed to compute the objective value
        '''
        
        cost_matrix = []
        n = len(students)
        k = len(schools)
        
        for i in range(n):
            student = students[i]
            cost = []               # list to store the costs for each school that student i might be matched with
            
            for j in range(k):
                school_name = j+1
                school = schools[j]
                
                # find how high the student ranked the school
                if school_name in student.prefs:
                    student_rank = student.prefs.index(school_name) + 1
                else:
                    student_rank = outside_prefs
                
                # find how high the school ranked the student                
                if student.name in school.prefs:
                    school_rank = school.prefs.index(student.name)
                else:
                    print('Whoops, this student was not ranked by the school!')
                    print(student.name, school.name, school.prefs)
                
                c = w*student_rank + (1-w)*school_rank      # compute the cost for the i,j-pair
                cost.append(c)                              # add c_i,j to the cost list for the student
                
            cost_matrix.append(cost)                        # add the row to the cost matrix
        
        return cost_matrix

    def getResults(self,m,x,students,schools):        
        n = len(students)
        k = len(schools)
        
        for i in range(n):
            student = students[i]
            for j in range(k):
                sol = x[i,j].getAttr('x')
                if sol == 1:
                    school  = schools[j]
                    self.placeStudent(student, school)
                    self.accepted.append(student)
                    break
                
            if student not in self.accepted:
                self.no_schools_left.append(student)            
    
    def run(self, weight):
        students = self.students.copy()
        schools  = self.schools.copy()
        
        n = len(students)
        k = len(schools)
        
        outside_prefs = k   # the r-value for topics outside the student's top 3
        
        # model
        GRB_LICENSE_FILE = 'C:\gurobi\gurobi.lic'
        
        m = gp.Model('Matching')
        m.Params.OutputFlag = 0  
        
        # variables
        A = range(n)
        B = range(k)
        x = m.addVars(A, B, vtype='b', name='x')
        
        # add constraints
        m = self.addConstraints(m,x,students,schools)
        
        # set up the cost matrix
        costs = self.addCosts(students,schools,outside_prefs,weight)
        
        # setting the objective and solving it
        obj = 0
        for i in range(n):
            for j in range(k):
                obj += (costs[i][j] * x[i,j])
        
        m.setObjective(obj, gp.GRB.MINIMIZE)
        m.optimize()
        self.getResults(m,x,students,schools)
        
        m.dispose()