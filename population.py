from timetable import Timetable
from course import Course
from lecturer import Lecturer
from room import Room

class Population:
    
    def __init__(self, timetables=None):
        self.timetables = timetables if timetables is not None else []
    
    def add_timetable(self, timetable):
        self.timetables.append(timetable)
    
    def get_timetables(self):
        return self.timetables
    
    def size(self):
        return len(self.timetables)
    
    def sort_by_fitness(self, reverse=True):
        self.timetables.sort(
            key=lambda t: t.fitness if t.fitness is not None else float('-inf'),
            reverse=reverse
        )
    
    def get_best(self, n):
        self.sort_by_fitness()
        return self.timetables[:n]
    
    def get_worst(self, n):
        self.sort_by_fitness()
        return self.timetables[-n:]
    
    @staticmethod
    def generate_random(size, courses, lecturers, rooms):
        population = Population()
        for _ in range(size):
            timetable = Timetable.generate_random(courses, lecturers, rooms)
            population.add_timetable(timetable)
        return population
