class Timeslot:
    
    DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday"]
    HOURS = [8, 10, 12, 14, 16]
    
    def __init__(self, day, hour):
        if day < 0 or day >= len(self.DAYS):
            raise ValueError(f"Day must be between 0 and {len(self.DAYS)-1}")
        if hour < 0 or hour >= len(self.HOURS):
            raise ValueError(f"Hour must be between 0 and {len(self.HOURS)-1}")
        
        self.day = day
        self.hour = hour
    
    def get_day_name(self):
        return self.DAYS[self.day]
    
    def get_hour_range(self):
        start_hour = self.HOURS[self.hour]
        end_hour = start_hour + 2
        return f"{start_hour}-{end_hour}"
    
    def __str__(self):
        return f"{self.get_day_name()} {self.get_hour_range()}"
    
    def __repr__(self):
        return f"Timeslot(day={self.day}, hour={self.hour})"
    
    def __eq__(self, other):
        if isinstance(other, Timeslot):
            return self.day == other.day and self.hour == other.hour
        return False
    
    def __hash__(self):
        return hash((self.day, self.hour))
    
    @staticmethod
    def get_all_timeslots():
        timeslots = []
        for day in range(len(Timeslot.DAYS)):
            for hour in range(len(Timeslot.HOURS)):
                timeslots.append(Timeslot(day, hour))
        return timeslots
    
    @staticmethod
    def get_random_timeslot():
        import random
        day = random.randint(0, len(Timeslot.DAYS) - 1)
        hour = random.randint(0, len(Timeslot.HOURS) - 1)
        return Timeslot(day, hour)
