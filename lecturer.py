class Lecturer:
    
    def __init__(self, name):
      
        self.name = name
    
    def __str__(self):
        return f"Lecturer({self.name})"
    
    def __repr__(self):
        return self.__str__()
    
    def __eq__(self, other):
        if isinstance(other, Lecturer):
            return self.name == other.name
        return False
    
    def __hash__(self):
        return hash(self.name)





