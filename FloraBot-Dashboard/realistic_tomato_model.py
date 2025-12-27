"""
Realistic Tomato Growth Model for the Tomato Management App
Based on actual tomato growth patterns and scientific literature
"""

import datetime
import math
import random
import numpy as np


class RealisticTomatoModel:
    """
    A more realistic tomato growth model based on research literature and actual growth patterns.
    
    This model simulates tomato growth with realistic responses to:
    - Fertilizer applications
    - Irrigation
    - Growth stages
    - Environmental stress
    """
    
    def __init__(self):
        # Initial state variables
        self.growth_stage = 0.0
        self.fruit_weight = 0.0
        self.biomass = 0.0
        self.soil_n = 50.0  # kg/ha
        self.soil_water = 25.0  # mm
        self.water_stress = 0.0
        self.nitrogen_stress = 0.0
        self.days_since_planting = 0
        self.fertilizer_applied = 0.0
        self.irrigation_applied = 0.0
        
        # Growth parameters (configurable for different tomato varieties)
        self.days_to_maturity = 120
        self.vegetative_end = 40  # days
        self.flowering_start = 35  # days
        self.fruiting_start = 50  # days
        self.ripening_start = 90  # days
        
        # Efficiency parameters
        self.fertilizer_efficiency = 1.0
        self.water_efficiency = 1.0
        self.stress_tolerance = 0.5
        
        # Environmental conditions
        self.temperature = 25.0  # °C
        self.light_hours = 12.0  # hours
        
        # Production potentials
        self.max_fruit_weight = 120.0  # g/m²
        self.max_biomass = 180.0  # g/m²
        
        # Random variation (0-1, where 0 is deterministic)
        self.randomness = 0.1
        
        # Current date
        self.current_date = datetime.date.today()
    
    def setup_tomato_model(self, planting_date=None):
        """Initialize or reset the tomato model with a planting date"""
        self.growth_stage = 0.0
        self.fruit_weight = 0.0
        self.biomass = 5.0  # Starting with some initial seedling biomass
        self.soil_n = 50.0
        self.soil_water = 25.0
        self.water_stress = 0.0
        self.nitrogen_stress = 0.0
        self.days_since_planting = 0
        self.fertilizer_applied = 0.0
        self.irrigation_applied = 0.0
        
        if planting_date:
            self.current_date = planting_date
        else:
            self.current_date = datetime.date.today()
            
        return True
    
    def apply_randomness(self, value, factor=1.0):
        """Apply random variation to a value"""
        if self.randomness == 0:
            return value
            
        random_factor = 1.0 + (random.random() * 2 - 1) * self.randomness * factor
        return value * random_factor
    
    def calculate_growth_stage(self):
        """Calculate growth stage (0-2) based on days since planting"""
        if self.days_since_planting < self.vegetative_end:
            # Vegetative phase (0-0.5)
            return min(0.5, (self.days_since_planting / self.vegetative_end) * 0.5)
        elif self.days_since_planting < self.ripening_start:
            # Flowering and fruiting phase (0.5-1.5)
            fruiting_duration = self.ripening_start - self.fruiting_start
            days_in_fruiting = self.days_since_planting - self.fruiting_start
            return 0.5 + min(1.0, (days_in_fruiting / fruiting_duration) * 1.0)
        else:
            # Ripening phase (1.5-2.0)
            ripening_duration = self.days_to_maturity - self.ripening_start
            days_in_ripening = self.days_since_planting - self.ripening_start
            return 1.5 + min(0.5, (days_in_ripening / ripening_duration) * 0.5)
    
    def calculate_water_usage(self, growth_stage):
        """Calculate daily water usage based on growth stage"""
        if growth_stage < 0.5:
            # Vegetative phase - moderate water usage
            base_usage = 2.0 + growth_stage * 2.0
        elif growth_stage < 1.5:
            # Flowering and fruiting - higher water usage
            base_usage = 3.0 + (growth_stage - 0.5) * 1.5
        else:
            # Ripening - decreasing water usage
            base_usage = 3.5 - (growth_stage - 1.5) * 3.0
            
        # Adjust for temperature (higher temp = more water usage)
        temp_factor = max(0.5, min(1.5, self.temperature / 25))
        
        return self.apply_randomness(base_usage * temp_factor, 0.5)
    
    def calculate_nitrogen_usage(self, growth_stage):
        """Calculate daily nitrogen usage based on growth stage"""
        if growth_stage < 0.5:
            # Vegetative phase - increasing N usage
            base_usage = 0.5 + growth_stage * 3.0
        elif growth_stage < 1.5:
            # Flowering and fruiting - higher N usage
            base_usage = 2.0 + (growth_stage - 0.5) * 0.5
        else:
            # Ripening - decreasing N usage
            base_usage = 2.0 - (growth_stage - 1.5) * 2.0
            
        return self.apply_randomness(base_usage, 0.3)
    
    def calculate_stress_factors(self):
        """Calculate nitrogen and water stress based on soil conditions"""
        growth_stage = self.growth_stage
        
        # Calculate nitrogen stress (0-1)
        if growth_stage < 0.5:
            optimal_n = 40 + growth_stage * 20
        elif growth_stage < 1.5:
            optimal_n = 50 + (growth_stage - 0.5) * 10
        else:
            optimal_n = 55 - (growth_stage - 1.5) * 20
            
        nitrogen_stress = max(0, min(1, 1 - (self.soil_n / optimal_n)))
        
        # Calculate water stress (0-1)
        if growth_stage < 0.5:
            optimal_water = 20 + growth_stage * 10
        elif growth_stage < 1.5:
            optimal_water = 25 + (growth_stage - 0.5) * 15
        else:
            optimal_water = 30 - (growth_stage - 1.5) * 10
            
        water_stress = max(0, min(1, 1 - (self.soil_water / optimal_water)))
        
        # Apply stress tolerance of the variety
        stress_modifier = 1.0 - self.stress_tolerance * 0.5
        nitrogen_stress *= stress_modifier
        water_stress *= stress_modifier
        
        return nitrogen_stress, water_stress
    
    def calculate_biomass_gain(self, growth_stage, nitrogen_stress, water_stress, days_elapsed):
        """Calculate biomass gain based on growth stage and stress factors"""
        if growth_stage < 0.5:
            # Vegetative phase - rapid biomass accumulation
            potential_gain = 2.0 + growth_stage * 6.0
        elif growth_stage < 1.5:
            # Flowering and fruiting - moderate biomass accumulation
            potential_gain = 4.0 - (growth_stage - 0.5) * 2.0
        else:
            # Ripening - minimal biomass accumulation
            potential_gain = 1.0 - (growth_stage - 1.5) * 1.0
            
        # Apply stress factors
        stress_factor = (1 - nitrogen_stress * 0.8) * (1 - water_stress * 0.9)
        
        # Apply variety efficiency
        efficiency = self.fertilizer_efficiency * 0.7 + self.water_efficiency * 0.3
        potential_gain *= efficiency
        
        # Apply randomness and calculate final gain
        daily_gain = self.apply_randomness(potential_gain * stress_factor, 0.2)
        
        return daily_gain * days_elapsed
    
    def calculate_fruit_gain(self, growth_stage, nitrogen_stress, water_stress, days_elapsed):
        """Calculate fruit weight gain based on growth stage and stress factors"""
        potential_gain = 0
        
        if growth_stage < 0.5:
            # Vegetative phase - no fruit development
            potential_gain = 0
        elif growth_stage < 1.5:
            # Flowering and fruiting - sigmoid pattern of fruit development
            fruiting_progress = (growth_stage - 0.5) / 1.0
            # Sigmoid function to model fruit development curve
            sigmoid_factor = 1 / (1 + math.exp(-12 * (fruiting_progress - 0.5)))
            potential_gain = 5.0 * sigmoid_factor
        else:
            # Ripening - slowing fruit development
            potential_gain = 2.0 - (growth_stage - 1.5) * 3.0
            potential_gain = max(0, potential_gain)
            
        # Apply stress factors - fruit is more sensitive to stress than biomass
        stress_factor = (1 - nitrogen_stress * 0.9) * (1 - water_stress * 1.0)
        
        # Apply variety efficiency
        efficiency = self.fertilizer_efficiency * 0.5 + self.water_efficiency * 0.5
        potential_gain *= efficiency
        
        # Apply randomness and calculate final gain
        daily_gain = self.apply_randomness(potential_gain * stress_factor, 0.3)
        
        return daily_gain * days_elapsed
    
    def run(self, days, nitrogen_amount=0, irrigation_amount=0):
        """Run the model for a number of days with specific inputs"""
        # Store initial inputs for tracking
        self.fertilizer_applied = nitrogen_amount
        self.irrigation_applied = irrigation_amount
        
        # Add fertilizer and water to soil
        self.soil_n += nitrogen_amount * 10  # Convert g/m² to kg/ha
        self.soil_water += irrigation_amount
        
        # Simulate each day individually
        for _ in range(days):
            # Advance day counter
            self.days_since_planting += 1
            self.current_date += datetime.timedelta(days=1)
            
            # Calculate growth stage
            self.growth_stage = self.calculate_growth_stage()
            
            # Calculate resource usage
            water_usage = self.calculate_water_usage(self.growth_stage)
            nitrogen_usage = self.calculate_nitrogen_usage(self.growth_stage)
            
            # Update soil resources (capped at minimum values)
            self.soil_water = max(5, self.soil_water - water_usage)
            self.soil_n = max(5, self.soil_n - nitrogen_usage)
            
            # Calculate stress factors
            self.nitrogen_stress, self.water_stress = self.calculate_stress_factors()
            
            # Calculate growth
            biomass_gain = self.calculate_biomass_gain(
                self.growth_stage, self.nitrogen_stress, self.water_stress, 1
            )
            
            fruit_gain = self.calculate_fruit_gain(
                self.growth_stage, self.nitrogen_stress, self.water_stress, 1
            )
            
            # Update plant state
            self.biomass += biomass_gain
            self.fruit_weight += fruit_gain
        
        # Return current state
        return {
            'day': self.current_date,
            'growth_stage': self.growth_stage,
            'fruit_weight': self.fruit_weight,
            'biomass': self.biomass,
            'soil_n': self.soil_n,
            'soil_water': self.soil_water,
            'water_stress': self.water_stress,
            'nitrogen_stress': self.nitrogen_stress,
            'days_since_planting': self.days_since_planting,
            'fertilizer_applied': nitrogen_amount,
            'irrigation_applied': irrigation_amount
        }


class RealisticTomatoDSS:
    """Decision Support System for tomato management using the realistic model"""
    
    def __init__(self, model_path="model.zip"):
        self.dssat_model = RealisticTomatoModel()
        self.planting_date = None
        self.current_date = datetime.date.today()
        self.management_history = []
        self.season_log = {
            'dates': [],
            'fertilizer_applied': [],
            'irrigation_applied': [],
            'fruit_weight': [],
            'biomass': [],
            'soil_n': [],
            'soil_water': [],
            'water_stress': []
        }
    
    def set_planting_date(self, planting_date):
        """Set the planting date and initialize the model"""
        self.planting_date = planting_date
        self.current_date = planting_date
        return self.dssat_model.setup_tomato_model(planting_date)
    
    def get_recommendation(self):
        """Get fertilizer and irrigation recommendations based on current crop state"""
        state = self.dssat_model.run(0)
        
        # Growth stage-dependent recommendations
        growth_stage = state['growth_stage']
        soil_n = state['soil_n']
        soil_water = state['soil_water']
        water_stress = state['water_stress']
        
        # Fertilizer recommendation
        if growth_stage < 0.5:
            # Vegetative stage - focus on building strong plants
            if soil_n < 30:
                fert_action = 2  # High need
                fert_amount = 2.0
                fert_reasoning = "Nitrogen levels are low during critical vegetative growth stage."
            elif soil_n < 50:
                fert_action = 1  # Moderate need
                fert_amount = 1.0
                fert_reasoning = "Moderate nitrogen application recommended to support vegetative growth."
            else:
                fert_action = 0  # No need
                fert_amount = 0.0
                fert_reasoning = "Nitrogen levels sufficient for current vegetative stage."
        elif growth_stage < 1.5:
            # Flowering and fruiting stage - balanced nutrition needed
            if soil_n < 40:
                fert_action = 1
                fert_amount = 1.5
                fert_reasoning = "Additional nitrogen needed to support fruit development stage."
            elif soil_n < 60:
                fert_action = 1
                fert_amount = 0.75
                fert_reasoning = "Light nitrogen application recommended during fruiting stage."
            else:
                fert_action = 0
                fert_amount = 0.0
                fert_reasoning = "Nitrogen levels adequate for current fruiting stage."
        else:
            # Ripening stage - reduce nitrogen
            if soil_n < 30:
                fert_action = 1
                fert_amount = 0.5
                fert_reasoning = "Minimal nitrogen recommended as plants enter ripening stage."
            else:
                fert_action = 0
                fert_amount = 0.0
                fert_reasoning = "No nitrogen needed during ripening stage; excess N may delay ripening."
        
        # Irrigation recommendation
        if water_stress > 0.5:
            irr_action = 3  # High need
            irr_amount = 15.0
            irr_reasoning = "High water stress detected; immediate irrigation needed."
        elif water_stress > 0.3:
            irr_action = 2  # Moderate need
            irr_amount = 10.0
            irr_reasoning = "Moderate water stress; irrigation recommended to prevent yield loss."
        elif water_stress > 0.1:
            irr_action = 1  # Low need
            irr_amount = 5.0
            irr_reasoning = "Slight water stress; light irrigation recommended."
        else:
            irr_action = 0  # No need
            irr_amount = 0.0
            irr_reasoning = "Soil moisture adequate; no irrigation needed at this time."
        
        return {
            'day': state['day'],
            'days_since_planting': state['days_since_planting'],
            'growth_stage': state['growth_stage'],
            'fert_action': fert_action,
            'irr_action': irr_action,
            'fertilizer_amount': fert_amount,
            'irrigation_amount': irr_amount,
            'fertilizer_amount_per_ha': fert_amount * 10,  # Convert g/m² to kg/ha
            'fert_reasoning': fert_reasoning,
            'irr_reasoning': irr_reasoning,
            'soil_n': state['soil_n'],
            'soil_water': state['soil_water'],
            'water_stress': state['water_stress'],
            'fruit_weight': state['fruit_weight'],
            'biomass': state['biomass']
        }
    
    def simulate_days(self, days, apply_recommendation=True):
        """Simulate a specific number of days with or without recommendations"""
        if apply_recommendation:
            rec = self.get_recommendation()
            fert_amount = rec['fertilizer_amount']
            irr_amount = rec['irrigation_amount']
        else:
            fert_amount = 0
            irr_amount = 0
        
        result = self.dssat_model.run(days, fert_amount, irr_amount)
        self.current_date = result['day']
        
        # Record this management action
        action_data = {
            'date': self.current_date.strftime('%Y-%m-%d'),
            'days_since_planting': result['days_since_planting'],
            'growth_stage': result['growth_stage'],
            'fert_amount': fert_amount,
            'irr_amount': irr_amount,
            'fruit_weight': result['fruit_weight'],
            'biomass': result['biomass'],
            'soil_n': result['soil_n'],
            'soil_water': result['soil_water'],
            'water_stress': result['water_stress']
        }
        self.management_history.append(action_data)
        
        # Update season log
        self.season_log['dates'].append(self.current_date.strftime('%Y-%m-%d'))
        self.season_log['fertilizer_applied'].append(fert_amount)
        self.season_log['irrigation_applied'].append(irr_amount)
        self.season_log['fruit_weight'].append(result['fruit_weight'])
        self.season_log['biomass'].append(result['biomass'])
        self.season_log['soil_n'].append(result['soil_n'])
        self.season_log['soil_water'].append(result['soil_water'])
        self.season_log['water_stress'].append(result['water_stress'])
        
        return result
    
    def run_until_harvest(self, interval=7, apply_recommendations=True, reset_to_start=True):
        """Run a full season simulation until harvest"""
        if reset_to_start:
            self.dssat_model.setup_tomato_model(self.planting_date)
            self.current_date = self.planting_date
            self.management_history = []
            self.season_log = {
                'dates': [],
                'fertilizer_applied': [],
                'irrigation_applied': [],
                'fruit_weight': [],
                'biomass': [],
                'soil_n': [],
                'soil_water': [],
                'water_stress': []
            }
        
        # Simulate until harvest (growth_stage >= 2.0)
        days_limit = 150  # Safety limit to prevent infinite loops
        counter = 0
        
        while self.dssat_model.growth_stage < 2.0 and counter < days_limit:
            if apply_recommendations:
                rec = self.get_recommendation()
                fert_amount = rec['fertilizer_amount']
                irr_amount = rec['irrigation_amount']
            else:
                fert_amount = 0
                irr_amount = 0
            
            result = self.dssat_model.run(interval, fert_amount, irr_amount)
            self.current_date = result['day']
            
            # Record this management action
            action_data = {
                'date': self.current_date.strftime('%Y-%m-%d'),
                'days_since_planting': result['days_since_planting'],
                'growth_stage': result['growth_stage'],
                'fert_amount': fert_amount,
                'irr_amount': irr_amount,
                'fruit_weight': result['fruit_weight'],
                'biomass': result['biomass'],
                'soil_n': result['soil_n'],
                'soil_water': result['soil_water'],
                'water_stress': result['water_stress']
            }
            self.management_history.append(action_data)
            
            # Update season log
            self.season_log['dates'].append(self.current_date.strftime('%Y-%m-%d'))
            self.season_log['fertilizer_applied'].append(fert_amount)
            self.season_log['irrigation_applied'].append(irr_amount)
            self.season_log['fruit_weight'].append(result['fruit_weight'])
            self.season_log['biomass'].append(result['biomass'])
            self.season_log['soil_n'].append(result['soil_n'])
            self.season_log['soil_water'].append(result['soil_water'])
            self.season_log['water_stress'].append(result['water_stress'])
            
            counter += 1
        
        # Calculate totals
        total_fert = sum(self.season_log['fertilizer_applied'])
        total_irr = sum(self.season_log['irrigation_applied'])
        
        return {
            'final_fruit_weight': self.dssat_model.fruit_weight,
            'final_biomass': self.dssat_model.biomass,
            'days_to_harvest': self.dssat_model.days_since_planting,
            'days_simulated': counter * interval,
            'total_fertilizer': total_fert,
            'total_irrigation': total_irr,
            'management_history': self.management_history,
            'season_log': self.season_log
        }