import random
from course import Course
from lecturer import Lecturer
from timeslot import Timeslot
from room import Room

class Timetable:
    
    def __init__(self, genes=None):
        self.genes = genes if genes is not None else []
        self.fitness = None
        self.room = None
    
    def add_gene(self, course_name, lecturer_name, timeslot, room_name):
        self.genes.append((course_name, lecturer_name, timeslot, room_name))
    
    def get_genes(self):
        return self.genes
    
    def copy(self):
        new_timetable = Timetable()
        new_timetable.genes = [
            (course, lecturer, timeslot, room)
            for course, lecturer, timeslot, room in self.genes
        ]
        new_timetable.fitness = self.fitness
        return new_timetable
    
    def __str__(self):
        return f"Timetable({len(self.genes)} genes, fitness={self.fitness})"
    
    def __repr__(self):
        return self.__str__()
    
    @staticmethod
    def generate_random(courses, lecturers, rooms):
        timetable = Timetable()
        
        if not courses:
            return timetable
        
        if not rooms:
            return timetable
        
        for course in courses:
            if not course.requirements:
                continue
            
            for lecturer_name, hours_per_week in course.requirements.items():
                if hours_per_week <= 0:
                    continue
                    
                num_lectures = hours_per_week // 2
                
                for _ in range(num_lectures):
                    timeslot = Timeslot.get_random_timeslot()
                    room = random.choice(rooms)
                    timetable.add_gene(course.name, lecturer_name, timeslot, room.name)
        
        return timetable
