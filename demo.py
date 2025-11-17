## Script to be executed with conda distributed tudatpy 1.0

import os
import sys
import traceback

import numpy as np
from tudatpy.interface import spice
from tudatpy.dynamics import parameters_setup
from tudatpy.dynamics import simulator, environment, environment_setup, propagation_setup


from tudatpy.estimation.observable_models_setup import links
from tudatpy.estimation import estimation_analysis, observations_setup
from tudatpy.estimation import observable_models_setup



def load_min_kernels(multi_arc_times):

    spice.load_standard_kernels()

    for arc_id in list(multi_arc_times):
        kernel_dir = './kernels/' + arc_id

        for file_name in os.listdir(kernel_dir):
            spice.load_kernel(os.path.join(kernel_dir, file_name))
            print("Loaded kernel {}".format(os.path.join(kernel_dir, file_name)))


def setup_min_environment(multi_arc_times):

    ## NATURAL BODIES

    time_values = multi_arc_times.values()
    min_time, max_time = min(time_values)[0] - 60*60, max(time_values)[-1] + 60*60

    bodies_to_create = ["Saturn", "Titan"]
    body_settings = environment_setup.get_default_body_settings(bodies_to_create, "SSB", "J2000")

    body_settings.get("Saturn").ephemeris_settings = environment_setup.ephemeris.direct_spice(
        "SSB", "J2000")
    body_settings.get("Titan").ephemeris_settings = environment_setup.ephemeris.interpolated_spice(
        min_time, max_time, 30, "Saturn", "J2000")

    ## SPACECRAFT

    body_settings.add_empty_settings("CASSINI")
    # Set empty ephemeris for Cassini
    body_settings.get("CASSINI").ephemeris_settings = environment_setup.ephemeris.tabulated(dict(), "Titan", "J2000")


    ## ADJUST EPHEMERIS SETTINGS FOR MULTI ARC TYPE
    if len(list(multi_arc_times)) > 1:
        body_settings.get("Titan").ephemeris_settings.make_multi_arc_ephemeris = True
        body_settings.get('CASSINI').ephemeris_settings.make_multi_arc_ephemeris = True


    return environment_setup.create_system_of_bodies(body_settings)


def setup_min_propagation(multi_arc_times, bodies, run_id):

    bodies_to_propagate = ["CASSINI"]
    central_bodies = ["Titan"]

    acceleration_settings_dict = dict(

    CASSINI=dict(

        Saturn=[propagation_setup.acceleration.point_mass_gravity()],
        Titan=[propagation_setup.acceleration.point_mass_gravity()]

        )
    )

    acceleration_model = propagation_setup.create_acceleration_models(
        body_system=bodies,
        selected_acceleration_per_body=acceleration_settings_dict,
        bodies_to_propagate=bodies_to_propagate,
        central_bodies=central_bodies
    )

    integrator_settings = propagation_setup.integrator.runge_kutta_fixed_step(
        30, coefficient_set=propagation_setup.integrator.CoefficientSets.rkf_78
    )

    propagators_list = []


    if run_id == 0:    # set processing setting on multi-arc level

        print("\n\n ... set processing setting on multi-arc level ... ")

        for arc_id in list(multi_arc_times):

            # Get System Initial State
            system_initial_state = spice.get_body_cartesian_state_at_epoch(
                    '-82', "Titan", "J2000", "None", multi_arc_times[arc_id][1])

            # Create termination condition settings
            termination_condition = propagation_setup.propagator.non_sequential_termination(
                propagation_setup.propagator.time_termination(multi_arc_times[arc_id][-1]),
                propagation_setup.propagator.time_termination(multi_arc_times[arc_id][0]))

            # Create Propagator Settings
            propagator_settings = propagation_setup.propagator.translational(
                central_bodies, acceleration_model, bodies_to_propagate, system_initial_state,
                multi_arc_times[arc_id][1],
                integrator_settings,
                termination_condition)

            propagator_settings.print_settings.print_initial_and_final_conditions = True
            propagator_settings.processing_settings.set_integrated_result = True
            propagators_list.append(propagator_settings)


        multi_arc_propagator_settings = propagation_setup.propagator.multi_arc(propagators_list)
        multi_arc_propagator_settings.processing_settings.set_integrated_result = True
        return_settings = multi_arc_propagator_settings  # type translational multi-arc

        return return_settings


    if run_id == 1:     # set processing setting on single arc level

        print("\n\n ... set processing setting on single-arc level ... ")

        for arc_id in list(multi_arc_times):
            # Get System Initial State
            system_initial_state = spice.get_body_cartesian_state_at_epoch(
                '-82', "Titan", "J2000", "None", multi_arc_times[arc_id][1])

            # Create termination condition settings
            termination_condition = propagation_setup.propagator.non_sequential_termination(
                propagation_setup.propagator.time_termination(multi_arc_times[arc_id][-1]),
                propagation_setup.propagator.time_termination(multi_arc_times[arc_id][0]))

            # Create Propagator Settings
            propagator_settings = propagation_setup.propagator.translational(
                central_bodies, acceleration_model, bodies_to_propagate, system_initial_state,
                multi_arc_times[arc_id][1],
                integrator_settings,
                termination_condition)

            propagator_settings.print_settings.print_initial_and_final_conditions = True
            propagator_settings.processing_settings.set_integrated_result = True
            propagators_list.append(propagator_settings)

        multi_arc_propagator_settings = propagation_setup.propagator.multi_arc(propagators_list)
        return_settings = multi_arc_propagator_settings  # type translational multi-arc

        return return_settings


    if run_id == 2:     # set processing setting on both levels

        print("\n\n ... set processing setting on both levels ... ")

        for arc_id in list(multi_arc_times):
            # Get System Initial State
            system_initial_state = spice.get_body_cartesian_state_at_epoch(
                '-82', "Titan", "J2000", "None", multi_arc_times[arc_id][1])

            # Create termination condition settings
            termination_condition = propagation_setup.propagator.non_sequential_termination(
                propagation_setup.propagator.time_termination(multi_arc_times[arc_id][-1]),
                propagation_setup.propagator.time_termination(multi_arc_times[arc_id][0]))

            # Create Propagator Settings
            propagator_settings = propagation_setup.propagator.translational(
                central_bodies, acceleration_model, bodies_to_propagate, system_initial_state,
                multi_arc_times[arc_id][1],
                integrator_settings,
                termination_condition)

            propagator_settings.print_settings.print_initial_and_final_conditions = True
            propagator_settings.processing_settings.set_integrated_result = True
            propagators_list.append(propagator_settings)

        multi_arc_propagator_settings = propagation_setup.propagator.multi_arc(propagators_list)
        multi_arc_propagator_settings.processing_settings.set_integrated_result = True
        return_settings = multi_arc_propagator_settings  # type translational multi-arc

        return return_settings


    if run_id == 3:     # set processing setting on both levels

        print("\n\n ... set processing setting on members of multi-arc object ... ")

        for arc_id in list(multi_arc_times):
            # Get System Initial State
            system_initial_state = spice.get_body_cartesian_state_at_epoch(
                '-82', "Titan", "J2000", "None", multi_arc_times[arc_id][1])

            # Create termination condition settings
            termination_condition = propagation_setup.propagator.non_sequential_termination(
                propagation_setup.propagator.time_termination(multi_arc_times[arc_id][-1]),
                propagation_setup.propagator.time_termination(multi_arc_times[arc_id][0]))

            # Create Propagator Settings
            propagator_settings = propagation_setup.propagator.translational(
                central_bodies, acceleration_model, bodies_to_propagate, system_initial_state,
                multi_arc_times[arc_id][1],
                integrator_settings,
                termination_condition)

            propagator_settings.print_settings.print_initial_and_final_conditions = True
            propagators_list.append(propagator_settings)

        multi_arc_propagator_settings = propagation_setup.propagator.multi_arc(propagators_list)
        for settings in multi_arc_propagator_settings.processing_settings.single_arc_settings:
            settings.set_integrated_result = True
        multi_arc_propagator_settings.processing_settings.set_integrated_result = True
        return_settings = multi_arc_propagator_settings  # type translational multi-arc

        return return_settings

"""
def setup_pseudo_observables(multi_arc_times, bodies):

    # times
    observation_times_per_arc = dict()
    for arc_id in list(multi_arc_times):
        central_epoch = multi_arc_times[arc_id][1]
        bounds = [central_epoch-(4*60*60), central_epoch+(4*60*60)]
        observation_times_per_arc[arc_id] = np.arange(bounds[0], bounds[1], 60)

    concatenated_observation_times = np.concatenate([np.array(l) for l in observation_times_per_arc.values()])

    # link
    link_ends = {
        links.observed_body: links.body_origin_link_end_id("CASSINI"),
        links.observer: links.body_origin_link_end_id("Titan")}
    link_definition = links.LinkDefinition(link_ends)

    relative_position_observation_settings = observable_models_setup.model_settings.relative_cartesian_position(link_definition)
    observation_type = observable_models_setup.model_settings.relative_position_observable_type

    observation_simulation_settings = observations_setup.observations_simulation_settings.tabulated_simulation_settings(
            observation_type, link_definition, concatenated_observation_times, reference_link_end_type=links.observed_body)

    # Create observation simulators
    observation_simulators = observations_setup.observations_simulation_settings.create_observation_simulators(
        [relative_position_observation_settings], bodies)
    # Get ephemeris states as ObservationCollection
    simulated_pseudo_observations = observations_setup.observations_wrapper.simulate_observations(
        [observation_simulation_settings],
        observation_simulators,
        bodies)

    return simulated_pseudo_observations, relative_position_observation_settings



def setup_parameters_to_estimate(bodies, multi_arc_times, propagator_settings):

    arc_initial_times = [vals[1] for vals in multi_arc_times.values()]
    parameters_to_estimate_settings = parameters_setup.initial_states(propagator_settings,
                                                                      bodies,
                                                                      arc_initial_times)

    parameters_to_estimate_settings.append(parameters_setup.gravitational_parameter("Saturn"))
    parameters_to_estimate_settings.append(parameters_setup.gravitational_parameter("Titan"))

    parameters_to_estimate = parameters_setup.create_parameter_set(parameters_to_estimate_settings,
                                                                   bodies,
                                                                   propagator_settings)

    original_parameter_vector = copy.deepcopy(parameters_to_estimate.parameter_vector)

    return parameters_to_estimate, original_parameter_vector



def perturb_parameters(multi_arc_times, params_to_estimate, incl_gm_perturbation=False):

    perturbed_parameter_vector = copy.deepcopy(params_to_estimate.parameter_vector)

    # 10m, 0.01 m/s on states
    new_initial_state_on_arc = []
    for arc_count in range(len(list(multi_arc_times))):
        for i in range(3):
            perturbed_parameter_vector[arc_count * 6 + i] += 10.0  # pos
            perturbed_parameter_vector[arc_count * 6 + (i + 3)] += 0.01  # vel

        new_initial_state_on_arc.append(perturbed_parameter_vector[arc_count * 6:(arc_count + 1) * 6])

    if incl_gm_perturbation:
        # 1% on gm parameters
        states_offset = 6 * len(list(multi_arc_times))
        for i in range(states_offset, len(perturbed_parameter_vector)):
            perturbed_parameter_vector[i] += 0.01 * perturbed_parameter_vector[i]

    #### THIS RIGHT HERE IS THE FIX FOR THE CURRENT SITUATION
    # if type(multi_arc_propagator_settings) == dynamics.propagation_setup.propagator.TranslationalStatePropagatorSettings:
    #   pass        # case single arc, no fix needed
    # else: # case multi-arc, reset states in propagator manually !! reset_initial_states_list function not exposed in normal distribution!!
    #    multi_arc_propagator_settings.reset_initial_states_list(new_initial_state_on_arc)  # case multi-arc, reset states in propagator manually

    params_to_estimate.parameter_vector = perturbed_parameter_vector

    return perturbed_parameter_vector
"""


def check_if_ephemeris_is_set_from_prop(bodies, dynamics_simulator, arc_times):

    test_epoch = arc_times["T011"][1] + 10*30

    spice_state = spice.get_body_cartesian_position_at_epoch(
        '-82', "Titan", "J2000", "None", test_epoch)

    env_state = bodies.get("CASSINI").ephemeris.cartesian_position(test_epoch)

    try:
        prop_state = dynamics_simulator.single_arc_simulators[0].state_history[test_epoch]
        print(f"spice_state: {spice_state}\n"
              f"env_state: {env_state}\n"
              f"prop_state: {prop_state[:3]}")

        if (prop_state[:3] == env_state).all():
            print("Confirmed: Body Ephemeris updated with propagation results!")
        else:
            print("Body Ephemeris NOT updated with propagation results!")


    except Exception as e:
        print(f"[EXCEPTION] {type(e).__name__}: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)






if __name__ == '__main__':

    arc_times = {'T011': (194272772.17759407, 194300783.54730034, 194321761.68536955),
                 'T022': (220538156.18891212, 220572386.58997726, 220606568.6838385)}

    load_min_kernels(arc_times)

    for i in range(4):

        print(f"\n\n========================================================================")
        print(f"====      Trial {i}                                                    ===")

        try:

            system_of_bodies = setup_min_environment(arc_times)

            propagation_settings = setup_min_propagation(arc_times, system_of_bodies, i)

            dynamics_simulator = simulator.create_dynamics_simulator(system_of_bodies, propagation_settings,
                                                                     simulate_dynamics_on_creation=True)

            check_if_ephemeris_is_set_from_prop(system_of_bodies, dynamics_simulator, arc_times)


        except Exception as e:
            print(f"[EXCEPTION] {type(e).__name__}: {e}", file=sys.stderr)
            traceback.print_exc(file=sys.stderr)
