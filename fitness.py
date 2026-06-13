from collections import defaultdict
from course import Course

class FitnessCalculator:
    
    def __init__(self, courses_dict, rooms):
        self.courses_dict = courses_dict
        self.rooms = rooms
        self.room_capacities = {room.name: room.capacity for room in rooms}
    
    def calculate_fitness(self, timetable):
        violations = 0
        clashes = []
        #rooms at same time
        room_timeslot_map = defaultdict(list)
        for i, (course_name, lecturer_name, timeslot, room_name) in enumerate(timetable.genes):
            key = (room_name, timeslot)
            room_timeslot_map[key].append(i)#("room1 ", ("monday 8-10"))[1,2]
        
        for key, gene_indices in room_timeslot_map.items():
            if len(gene_indices) > 1:
                room_name, timeslot = key
                clashes.append({# to check the clashes and detect it to himself for first hard constraint
                    'type': 'room_time_conflict',
                    'room': room_name,
                    'timeslot': timeslot,
                    'gene_indices': gene_indices.copy(),
                    'message': f"Room '{room_name}' has {len(gene_indices)} lectures at {timeslot}"
                })
                violations += len(gene_indices) - 1
        
        lecturer_timeslot_map = defaultdict(list)
        for i, (course_name, lecturer_name, timeslot, room_name) in enumerate(timetable.genes):
            key = (lecturer_name, timeslot)
            lecturer_timeslot_map[key].append(i)
        
        for key, gene_indices in lecturer_timeslot_map.items():
            if len(gene_indices) > 1:
                lecturer_name, timeslot = key
                clashes.append({# to check the clashes and detect it to himself for second hard constraint(lecturer time conflict)
                    'type': 'lecturer_time_conflict',
                    'lecturer': lecturer_name,
                    'timeslot': timeslot,
                    'gene_indices': gene_indices.copy(),
                    'message': f"Lecturer '{lecturer_name}' has {len(gene_indices)} lectures at {timeslot}"
                })
                violations += len(gene_indices) - 1
        
        timeslot_courses_map = defaultdict(list)
        for i, (course_name, lecturer_name, timeslot, room_name) in enumerate(timetable.genes):
            timeslot_courses_map[timeslot].append(course_name)
        
        for timeslot, course_names in timeslot_courses_map.items():
            for i, course1_name in enumerate(course_names):
                course1 = self.courses_dict.get(course1_name)
                if not course1:
                    continue
                
                for course2_name in course_names[i+1:]:
                    course2 = self.courses_dict.get(course2_name)
                    if not course2:
                        continue
                    
                    shared_departments = set(course1.consumed_by_departments) & set(course2.consumed_by_departments)
                    if shared_departments:
                        clashes.append({
                            'type': 'department_conflict',
                            'timeslot': timeslot,
                            'course_pair': (course1_name, course2_name),
                            'shared_departments': list(shared_departments),
                            'message': f"Courses '{course1_name}' and '{course2_name}' share departments {shared_departments} at {timeslot}"
                        })
                        violations += 1
        
        lecturer_day_map = defaultdict(lambda: defaultdict(list))
        for course_name, lecturer_name, timeslot, room_name in timetable.genes:
            lecturer_day_map[lecturer_name][timeslot.day].append(timeslot.hour)
        
        for lecturer_name, day_hours in lecturer_day_map.items():
            for day, hours in day_hours.items():
                hours_sorted = sorted(hours)
                for i in range(len(hours_sorted) - 1):
                    if hours_sorted[i+1] - hours_sorted[i] == 1:
                        violations += 0.5
        
        fitness = -violations
        timetable.fitness = fitness
        try:
            timetable.clashes = clashes
        except Exception:
            pass
        return fitness
    
    def is_valid_solution(self, timetable):
        room_timeslot_map = defaultdict(list)
        for course_name, lecturer_name, timeslot, room_name in timetable.genes:
            key = (room_name, timeslot)
            room_timeslot_map[key].append(1)
        
        for key, count in room_timeslot_map.items():
            if len(count) > 1:
                return False
        
        lecturer_timeslot_map = defaultdict(list)
        for course_name, lecturer_name, timeslot, room_name in timetable.genes:
            key = (lecturer_name, timeslot)
            lecturer_timeslot_map[key].append(1)
        
        for key, count in lecturer_timeslot_map.items():
            if len(count) > 1:
                return False
        
        timeslot_courses_map = defaultdict(list)
        for course_name, lecturer_name, timeslot, room_name in timetable.genes:
            timeslot_courses_map[timeslot].append(course_name)
        
        for timeslot, course_names in timeslot_courses_map.items():
            for i, course1_name in enumerate(course_names):
                course1 = self.courses_dict.get(course1_name)
                if not course1:
                    continue
                
                for course2_name in course_names[i+1:]:
                    course2 = self.courses_dict.get(course2_name)
                    if not course2:
                        continue
                    
                    shared_departments = set(course1.consumed_by_departments) & set(course2.consumed_by_departments)
                    if shared_departments:
                        return False
        
        return True
