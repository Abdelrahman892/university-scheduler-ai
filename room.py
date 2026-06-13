class Room:
    """Represents a room."""
    
    def __init__(self, name, capacity=None):
       
        self.name = name
        self.capacity = capacity
    
    def __str__(self):
        return f"Room({self.name})"
    
    def __repr__(self):
        return self.__str__()
    
    def __eq__(self, other):
        if isinstance(other, Room):
            return self.name == other.name
        return False
    
    def __hash__(self):
        return hash(self.name)





