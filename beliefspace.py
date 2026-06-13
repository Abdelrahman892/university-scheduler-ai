from collections import defaultdict

class BeliefSpace:
    
    def __init__(self):
        self.good_assignments = defaultdict(list)
        self.bad_assignments = defaultdict(list)
        self.good_rooms = defaultdict(list)
        self.compatible_courses = defaultdict(set)
    
    def update_from_timetable(self, timetable, courses_dict):
        for course_name, lecturer_name, timeslot, room_name in timetable.genes:
            key = (course_name, lecturer_name)
            
            if timeslot not in self.good_assignments[key]:
                self.good_assignments[key].append(timeslot)
            
            room_key = (course_name, lecturer_name, timeslot)
            if room_name not in self.good_rooms[room_key]:
                self.good_rooms[room_key].append(room_name)
            
            course = courses_dict.get(course_name)
            if course:
                for other_course_name, other_lecturer_name, other_timeslot, _ in timetable.genes:
                    if course_name != other_course_name:
                        if timeslot != other_timeslot:
                            self.compatible_courses[course_name].add(other_course_name)
    
    def get_good_timeslots(self, course_name, lecturer_name):
        key = (course_name, lecturer_name)
        return self.good_assignments.get(key, [])
    
    def get_good_room(self, course_name, lecturer_name, timeslot):
        key = (course_name, lecturer_name, timeslot)
        rooms = self.good_rooms.get(key, [])
        if rooms:
            import random
            return random.choice(rooms)
        return None
    
    def is_compatible(self, course1_name, course2_name):
        return course2_name in self.compatible_courses.get(course1_name, set())
    
    def clear(self):
        self.good_assignments.clear()
        self.bad_assignments.clear()
        self.good_rooms.clear()
        self.compatible_courses.clear()
    
    def __str__(self):
        return f"BeliefSpace(good_assignments={len(self.good_assignments)}, good_rooms={len(self.good_rooms)})"
