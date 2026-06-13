import random
import copy
from collections import defaultdict
from timetable import Timetable
from population import Population
from beliefspace import BeliefSpace
from fitness import FitnessCalculator
from timeslot import Timeslot

class CulturalAlgorithm:
    
    def __init__(self, courses, lecturers, rooms, population_size=100, 
                 elite_percentage=0.1, acceptance_percentage=0.2, 
                 mutation_rate=0.05, max_generations=1000,
                 stagnation_limit=30):
        self.courses = courses
        self.lecturers = lecturers
        self.rooms = rooms
        self.population_size = population_size
        self.elite_percentage = elite_percentage
        self.acceptance_percentage = acceptance_percentage
        self.mutation_rate = mutation_rate
        self.max_generations = max_generations
        self.stagnation_limit = stagnation_limit
        self.generations_without_improvement = 0
        self.best_fitness_so_far = None
        
        self.courses_dict = {course.name: course for course in courses}
        self.fitness_calculator = FitnessCalculator(self.courses_dict, rooms)
        self.belief_space = BeliefSpace()
        
        self.generation = 0
        self.best_fitness_history = []
        self.avg_fitness_history = []
        self.solution_found = False
        self.solution = None
        self.hard_solution_found = False
        self.hard_solution = None
    
    def initialize(self):
        self.population = Population.generate_random(
            self.population_size, self.courses, self.lecturers, self.rooms
        )
        self.belief_space = BeliefSpace()
        self.generation = 0
        self.solution_found = False
        self.solution = None
        self.hard_solution_found = False
        self.hard_solution = None
        self.best_fitness_history = []
        self.avg_fitness_history = []
        self.generations_without_improvement = 0
        self.best_fitness_so_far = None
    
    def evaluate_population(self):
        for timetable in self.population.get_timetables():
            self.fitness_calculator.calculate_fitness(timetable)
    
    def tournament_selection(self, tournament_size=5):
        tournament = random.sample(
            self.population.get_timetables(),
            min(tournament_size, self.population.size())
        )
        tournament.sort(
            key=lambda t: t.fitness if t.fitness is not None else float('-inf'),
            reverse=True
        )
        return tournament[0].copy()
    
    def day_based_crossover(self, parent1, parent2):
        swap_day = random.randint(0, len(Timeslot.DAYS) - 1)
        
        child1_genes = []
        child2_genes = []
        
        for gene in parent1.genes:
            course_name, lecturer_name, timeslot, room_name = gene
            if timeslot.day != swap_day:
                child1_genes.append(gene)
        
        for gene in parent2.genes:
            course_name, lecturer_name, timeslot, room_name = gene
            if timeslot.day != swap_day:
                child2_genes.append(gene)
        
        for gene in parent2.genes:
            course_name, lecturer_name, timeslot, room_name = gene
            if timeslot.day == swap_day:
                child1_genes.append(gene)
        
        for gene in parent1.genes:
            course_name, lecturer_name, timeslot, room_name = gene
            if timeslot.day == swap_day:
                child2_genes.append(gene)
        
        child1 = self._fix_gene_counts(Timetable(child1_genes))
        child2 = self._fix_gene_counts(Timetable(child2_genes))
        
        return child1, child2
    
    def _fix_gene_counts(self, timetable):
        current_counts = defaultdict(lambda: defaultdict(int))
        for course_name, lecturer_name, timeslot, room_name in timetable.genes:
            current_counts[course_name][lecturer_name] += 1
        
        required_genes = []
        for course in self.courses:
            for lecturer_name, hours_per_week in course.requirements.items():
                expected_lectures = hours_per_week // 2
                current_count = current_counts[course.name][lecturer_name]
                
                existing_genes = [
                    (c, l, t, r)
                    for c, l, t, r in timetable.genes
                    if c == course.name and l == lecturer_name
                ]
                
                if current_count < expected_lectures:
                    required_genes.extend(existing_genes)
                    for _ in range(expected_lectures - current_count):
                        timeslot = Timeslot.get_random_timeslot()
                        room = random.choice(self.rooms)
                        required_genes.append(
                            (course.name, lecturer_name, timeslot, room.name)
                        )
                elif current_count > expected_lectures:
                    required_genes.extend(existing_genes[:expected_lectures])
                else:
                    required_genes.extend(existing_genes)
        
        return Timetable(required_genes)
    
    def belief_influenced_mutation(self, timetable):
        mutated = timetable.copy()
        
        for i, (course_name, lecturer_name, timeslot, room_name) in enumerate(mutated.genes):
            if random.random() < self.mutation_rate:
                good_timeslots = self.belief_space.get_good_timeslots(course_name, lecturer_name)
                
                if good_timeslots and random.random() < 0.7:
                    new_timeslot = random.choice(good_timeslots)
                else:
                    new_timeslot = Timeslot.get_random_timeslot()
                
                good_room = self.belief_space.get_good_room(course_name, lecturer_name, new_timeslot)
                if good_room:
                    new_room_name = good_room
                else:
                    new_room_name = random.choice(self.rooms).name
                
                mutated.genes[i] = (
                    course_name, lecturer_name, new_timeslot, new_room_name
                )
        
        mutated = self._fix_gene_counts(mutated)
        return mutated
    
    def run(self):
        self.initialize()
        
        for generation in range(self.max_generations):
            self.generation = generation
            self.evaluate_population()
            self.population.sort_by_fitness()
            
            best_timetable = self.population.get_timetables()[0]
            if self.fitness_calculator.is_valid_solution(best_timetable):
                best_fitness_val = (
                    best_timetable.fitness
                    if best_timetable.fitness is not None
                    else float('-inf')
                )
                if best_fitness_val == 0:
                    self.solution_found = True
                    self.solution = best_timetable
                    return best_timetable
                else:
                    self.hard_solution_found = True
                    self.hard_solution = best_timetable.copy()
            
            best_fitness = (
                best_timetable.fitness
                if best_timetable.fitness is not None
                else float('-inf')
            )
            self.best_fitness_history.append(best_fitness)
            
            fitness_values = [
                t.fitness if t.fitness is not None else float('-inf')
                for t in self.population.get_timetables()
            ]
            try:
                avg = sum(fitness_values) / len(fitness_values) if fitness_values else float('-inf')
            except Exception:
                avg = float('-inf')
            self.avg_fitness_history.append(avg)
            
            if self.best_fitness_so_far is None:
                self.best_fitness_so_far = best_fitness
                self.generations_without_improvement = 0
            else:
                if best_fitness > self.best_fitness_so_far:
                    self.best_fitness_so_far = best_fitness
                    self.generations_without_improvement = 0
                elif best_fitness == self.best_fitness_so_far:
                    self.generations_without_improvement += 1
            
            if self.generations_without_improvement >= self.stagnation_limit:
                return best_timetable
            
            new_population = Population()
            
            elite_count = int(self.population_size * self.elite_percentage)
            elite = self.population.get_best(elite_count)
            for timetable in elite:
                new_population.add_timetable(timetable.copy())
            
            acceptance_count = int(self.population_size * self.acceptance_percentage)
            accepted = self.population.get_best(acceptance_count)
            for timetable in accepted:
                self.belief_space.update_from_timetable(
                    timetable, self.courses_dict
                )
            
            while new_population.size() < self.population_size:
                parent1 = self.tournament_selection()
                parent2 = self.tournament_selection()
                
                child1, child2 = self.day_based_crossover(parent1, parent2)
                
                child1 = self.belief_influenced_mutation(child1)
                child2 = self.belief_influenced_mutation(child2)
                
                self.fitness_calculator.calculate_fitness(child1)
                self.fitness_calculator.calculate_fitness(child2)
                
                new_population.add_timetable(child1)
                if new_population.size() < self.population_size:
                    new_population.add_timetable(child2)
            
            self.population = new_population
        
        self.population.sort_by_fitness()
        if self.hard_solution_found and self.hard_solution is not None:
            return self.hard_solution
        return (
            self.population.get_timetables()[0]
            if self.population.size() > 0
            else None
        )
    
    def get_statistics(self):
        return {
            'generation': self.generation,
            'solution_found': self.solution_found,
            'best_fitness_history': self.best_fitness_history,
            'current_best_fitness': (
                self.best_fitness_history[-1]
                if self.best_fitness_history
                else None
            ),
            'hard_solution_found': getattr(self, 'hard_solution_found', False)
        }
