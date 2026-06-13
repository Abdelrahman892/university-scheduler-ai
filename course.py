class Course:
    
    def __init__(self, name, offered_by_department, consumed_by_departments, requirements, student_count=None):
        self.name = name
        self.offered_by_department = offered_by_department
        self.consumed_by_departments = consumed_by_departments
        self.requirements = requirements
        
        if student_count is None:
            self.student_count = len(consumed_by_departments) * 30
        else:
            self.student_count = student_count
    
    def __str__(self):
        return f"Course({self.name}, offered_by={self.offered_by_department}, students={self.student_count})"
    
    def __repr__(self):
        return self.__str__()
    
    def __eq__(self, other):
        if isinstance(other, Course):
            return self.name == other.name
        return False
    
    def __hash__(self):
        return hash(self.name)
