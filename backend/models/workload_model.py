import numpy as np
import random
from typing import List, Dict

class WorkloadBalancer:
    """
    Workload balancing using Genetic Algorithm (GA) + Particle Swarm Optimization (PSO)
    Assigns cleaning jobs to employees based on skills, capacity, and current workload.
    """

    def __init__(self):
        # GA params
        self.ga_population_size = 50
        self.ga_generations = 100
        self.ga_mutation_rate = 0.1
        self.ga_crossover_rate = 0.8
        # PSO params
        self.pso_particles = 30
        self.pso_iterations = 50
        self.w = 0.7    # inertia
        self.c1 = 1.5   # cognitive
        self.c2 = 1.5   # social

    # ─────────────────────────────────────────
    # FITNESS FUNCTION (shared by GA & PSO)
    # ─────────────────────────────────────────
    def _fitness(self, assignment: List[int], employees: List[Dict], jobs: List[Dict]) -> float:
        score = 0.0
        workloads = {e['id']: 0.0 for e in employees}

        for job_idx, emp_idx in enumerate(assignment):
            if emp_idx >= len(employees):
                continue
            emp = employees[emp_idx]
            job = jobs[job_idx]

            # Skill match bonus
            required = set(job.get('required_skills', []))
            has = set(emp.get('skills', []))
            skill_score = len(required & has) / max(len(required), 1)
            score += skill_score * 40

            # Experience bonus
            score += min(emp.get('experience_years', 0), 5) * 3

            # Gender suitability (some tasks may require specific)
            if job.get('preferred_gender', 'any') in ['any', emp.get('gender', 'any')]:
                score += 10

            workloads[emp['id']] = workloads.get(emp['id'], 0) + job.get('duration_hours', 1)

        # Penalty for overload
        for emp in employees:
            load = workloads[emp['id']]
            capacity = emp.get('max_hours_per_day', 8)
            if load > capacity:
                score -= (load - capacity) * 20
            # Reward balanced workloads
            score -= abs(load - capacity * 0.8) * 2

        return score

    # ─────────────────────────────────────────
    # GENETIC ALGORITHM
    # ─────────────────────────────────────────
    def _ga_optimize(self, employees, jobs):
        n_jobs = len(jobs)
        n_emp = len(employees)

        def random_individual():
            return [random.randint(0, n_emp - 1) for _ in range(n_jobs)]

        population = [random_individual() for _ in range(self.ga_population_size)]

        for gen in range(self.ga_generations):
            fitness_scores = [self._fitness(ind, employees, jobs) for ind in population]
            sorted_pop = [x for _, x in sorted(zip(fitness_scores, population), reverse=True)]
            next_gen = sorted_pop[:10]  # elitism

            while len(next_gen) < self.ga_population_size:
                # Tournament selection
                p1 = random.choice(sorted_pop[:20])
                p2 = random.choice(sorted_pop[:20])

                # Crossover
                if random.random() < self.ga_crossover_rate:
                    point = random.randint(1, n_jobs - 1)
                    child = p1[:point] + p2[point:]
                else:
                    child = p1[:]

                # Mutation
                if random.random() < self.ga_mutation_rate:
                    idx = random.randint(0, n_jobs - 1)
                    child[idx] = random.randint(0, n_emp - 1)

                next_gen.append(child)

            population = next_gen

        best = max(population, key=lambda x: self._fitness(x, employees, jobs))
        return best, self._fitness(best, employees, jobs)

    # ─────────────────────────────────────────
    # PARTICLE SWARM OPTIMIZATION
    # ─────────────────────────────────────────
    def _pso_optimize(self, employees, jobs):
        n_jobs = len(jobs)
        n_emp = len(employees)

        positions = np.random.randint(0, n_emp, (self.pso_particles, n_jobs)).astype(float)
        velocities = np.zeros_like(positions)
        p_best = positions.copy()
        p_best_scores = np.array([self._fitness(p.astype(int).tolist(), employees, jobs)
                                   for p in positions])
        g_best = p_best[np.argmax(p_best_scores)].copy()
        g_best_score = np.max(p_best_scores)

        for _ in range(self.pso_iterations):
            r1, r2 = np.random.rand(2)
            velocities = (self.w * velocities
                          + self.c1 * r1 * (p_best - positions)
                          + self.c2 * r2 * (g_best - positions))
            positions = np.clip(positions + velocities, 0, n_emp - 1)
            pos_int = np.round(positions).astype(int)

            for i, p in enumerate(pos_int):
                score = self._fitness(p.tolist(), employees, jobs)
                if score > p_best_scores[i]:
                    p_best[i] = positions[i].copy()
                    p_best_scores[i] = score
                    if score > g_best_score:
                        g_best = positions[i].copy()
                        g_best_score = score

        best = np.round(g_best).astype(int).tolist()
        return best, g_best_score

    # ─────────────────────────────────────────
    # PUBLIC API
    # ─────────────────────────────────────────
    def assign(self, employees: List[Dict], jobs: List[Dict], method: str = 'hybrid') -> Dict:
        """
        employees: [{id, name, skills, experience_years, gender, max_hours_per_day, current_load}]
        jobs: [{id, title, required_skills, duration_hours, preferred_gender, priority}]
        method: 'ga' | 'pso' | 'hybrid'
        """
        if not employees or not jobs:
            return {'error': 'No employees or jobs provided'}

        if method == 'ga':
            best_assignment, score = self._ga_optimize(employees, jobs)
        elif method == 'pso':
            best_assignment, score = self._pso_optimize(employees, jobs)
        else:
            # Hybrid: run both, pick best
            ga_assign, ga_score = self._ga_optimize(employees, jobs)
            pso_assign, pso_score = self._pso_optimize(employees, jobs)
            best_assignment = ga_assign if ga_score >= pso_score else pso_assign
            score = max(ga_score, pso_score)

        # Build result
        assignments = []
        workloads = {e['id']: 0.0 for e in employees}

        for job_idx, emp_idx in enumerate(best_assignment):
            emp = employees[min(emp_idx, len(employees) - 1)]
            job = jobs[job_idx]
            workloads[emp['id']] += job.get('duration_hours', 1)
            assignments.append({
                'job_id': job['id'],
                'job_title': job.get('title', f'Job {job_idx + 1}'),
                'assigned_to': emp['id'],
                'employee_name': emp.get('name', 'Unknown'),
                'duration_hours': job.get('duration_hours', 1),
                'priority': job.get('priority', 'normal')
            })

        employee_summary = []
        for emp in employees:
            load = workloads[emp['id']]
            capacity = emp.get('max_hours_per_day', 8)
            employee_summary.append({
                'employee_id': emp['id'],
                'name': emp.get('name'),
                'assigned_hours': round(load, 1),
                'capacity_hours': capacity,
                'utilization_pct': round((load / capacity) * 100, 1) if capacity > 0 else 0,
                'status': 'overloaded' if load > capacity else 'optimal' if load >= capacity * 0.7 else 'underutilized'
            })

        return {
            'assignments': assignments,
            'employee_summary': employee_summary,
            'optimization_score': round(score, 2),
            'method_used': method,
            'total_jobs': len(jobs),
            'total_employees': len(employees)
        }
