import sys

path_to_kernel = <INSERT PATH TO KERNEL>
sys.path.insert(0, path_to_kernel)

from tudatpy.estimation import observations_setup

# ODF file with original DSS-63 not available in ramp tables issue, triggering warning from l.614processOdfFile
original_error_file = "./odf/S60TIGS2010_138_2325XMMMV1.ODF"

# ODF file from later arc, which does not include DSS-63 in transmitting role
without_DSS63_odf_file = "./odf/S77TIGF2013_047_1030XMMMV1.ODF"
with_DSS63_odf_file = "./odf/S77TIGS2013_046_2315X63MV1.ODF"


# different versions

#files_to_process = [original_error_file]  # original error, handled clean
#files_to_process = [original_error_file, without_DSS63_odf_file]  # no effect by adding second file (no DSS-63)
files_to_process = [original_error_file, with_DSS63_odf_file]   # unwanted effect by adding second file with DSS-63
#files_to_process = [with_DSS63_odf_file, original_error_file]   # unwanted effect persists, even when switching order

#files_to_process = [with_DSS63_odf_file]  # no issue with DSS-63 in second file, if loaded in isolation



# Load ODF files
multi_odf_file_contents = observations_setup.observations_wrapper.process_odf_data_multiple_files(
    files_to_process, 'CASSINI', True)

