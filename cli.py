import sys
import urllib
from urllib.request import Request
from urllib.error import HTTPError, URLError
import json
import argparse
from html import escape
from getpass import getpass

print ("Starting main script")

def request_bearer_token(verbosity=False):
    """A function to generate a bearer token. Requires secrets.json existing with correct values."""
    print ("Starting bearer token request process.")
    
    #Section to gather information from secret.json file containing credentials from steps here: https://docs.cribl.io/stream/api-tutorials/#create-credential
    #If the CLIENT_SECRET value is blank, will prompt the user for submission
    secretfile = open("secrets.json","r")
    try:
        secretdata = json.load(secretfile)
        client_id = secretdata["CLIENT_ID"]
        client_secret = secretdata["CLIENT_SECRET"]
        secretfile.close()
    except json.decoder.JSONDecodeError as e:
        print ("JSON Decode Error whilst getting secret file. Error was:",e)
        sys.exit("Program end")
    
    if client_secret == "":
        if (verbosity == True):
            print ("Client secret was not found in secrets file.")
        client_secret = getpass("Please provide the Client Secret value:")
    
    if (verbosity == True):
        print ("Client ID starts:",client_id[0:3],"Client Secret starts:",client_secret[0:3])

    request_url = "https://login.cribl.cloud/oauth/token"
    request_data = '{"grant_type":"client_credentials", "client_id": "'+client_id+'", "client_secret":"'+client_secret+'", "audience":"https://api.cribl.cloud"}'
    request_data_formatted = request_data.encode("utf-8")
    request_headers = {"content-type":"application/json"}
    
    url_request = urllib.request.Request(request_url,request_data_formatted,request_headers,None,False,"POST")
    
    try:
        url_output = urllib.request.urlopen(url_request)
        string_output = url_output.read().decode('utf-8')
        json_output = json.loads(string_output)
        bearer_token = json_output['access_token']
        if (verbosity == True):
            print ("Bearer token starts:",bearer_token[0:3])
            print ("Token scope is:",json_output['scope'])
            print ("Expiration is:",json_output['expires_in'])
            print ("Token type is:",json_output['token_type'])
        return (bearer_token)
    except HTTPError as e:
        print ("HTTP error was:",e)
        raise e
    except JSONDecodeError as e:
        print ("JSON decode error in the response from Cribl's API.")
        raise e
    
    print ("End of token generation")

def write_bearer_token_file(token):
    """ Writes a provided bearer token to the bearer.json file"""
    output_file = open("bearer.json","w")
    json_output = {}
    json_output["BEARER_TOKEN"] = token
    output_file.write(json.dumps(json_output))
    output_file.close()

def reset_secret_file():
    """Function call to reset secret file. For the secret file, Client ID is required, client secret is optional."""
    secretfile = open("secrets.json","w")
    json_output = {}
    json_output["CLIENT_ID"] = "client_id_goes_here"
    json_output["CLIENT_SECRET"] = ""
    secretfile.write(json.dumps(json_output))
    secretfile.close()

def clear_secret_file():
    """Function call to clear a secret file if one exists. Preserves CLIENT_ID"""
    client_id = "client_id_goes_here"
    try:
        secretfile = open("secrets.json","r")
        secretdata = json.load(secretfile)
        client_id = secretdata["CLIENT_ID"]
        secretfile.close()
    except:
        pass
    #Section to write output back into file    
    secretfile = open("secrets.json","w")
    json_output = {}
    json_output["CLIENT_ID"] = client_id
    json_output["CLIENT_SECRET"] = ""
    secretfile.write(json.dumps(json_output))
    secretfile.close()
    

def reset_bearer_file():
    """Function call to reset bearer file. Bearer file contains the 24 hour token."""
    bearerfile = open("bearer.json","w")
    json_output = {}
    json_output["BEARER_TOKEN"] = "bearer_token_goes_here"
    bearerfile.write(json.dumps(json_output))
    bearerfile.close()        

def reset_config_file():
    """Function call to reset config file"""
    configfile = open("config.json","w")
    json_output = {}
    json_output["PROD_WORKSPACE_ID"] = "Production_workspace_ID_goes_here"
    json_output["DEV_WORKSPACE_ID"] = "Development_workspace_ID_goes_here"
    json_output["ORG_ID"] = "Cribl_Cloud_Org_ID_goes_here"
    configfile.write(json.dumps(json_output))
    configfile.close() 

def cribl_api_call(base_url,endpoint_path,call,method,request_data='{}'):
    """Takes an API call and returns a JSON response"""
    #Section to gather bearer token value from bearer token file
    bearertokenfile = open("bearer.json")
    bearerdata = json.load(bearertokenfile)
    bearertokenfile.close()
    
    bearer_token = bearerdata["BEARER_TOKEN"]
    bearer_string = "Bearer "+bearer_token
    request_url = base_url+endpoint_path+call
    
    #Handling the JSON data
    request_data = json.loads(request_data)
    request_data_dump = json.dumps(request_data)
    request_data_formatted = request_data_dump.encode("utf-8")
    request_headers = {"Authorization":bearer_string,"Content-Type":"application/json"}
    
    #Preparing to make external request
    print ("Request is:",method,request_url)
    url_request = urllib.request.Request(request_url,request_data_formatted,request_headers,None,False,method)
    
    #Making request with error handling. Response from Cribl API will be a JSON object.
    try:
        url_output = urllib.request.urlopen(url_request)
        raw_data = url_output.read()
        trimmed_data = raw_data.decode("utf-8")[:]
        json_output = json.loads(trimmed_data)
        return (json_output)        
    except HTTPError as e:
        print ("HTTP error for API call. Error was:",e)
        raise e
    except URLError as e:
        print ("URL error for API call. Error was:",e)
        raise e

def list_pipelines(baseURL,group="default"):
    """Gets a list of pipelines in chosen group and returns it as a list"""
    print ("Attempting to list pipelines.")
    
    endpoint_path = "api/v1/m/"+group
    call = "/pipelines"
    
    try:
        json_output = cribl_api_call(baseURL,endpoint_path,call,"GET")
    except HTTPError:
        print ("HTTP error encountered during main call.")
        return
    list_of_pipelines = []
    
    for item in json_output["items"]:
        list_of_pipelines.append(item["id"])
    return list_of_pipelines


def list_groups(baseURL,product="stream"):
    """Lists all groups for given product and returns it as a list."""
    print ("Attempting to list groups")
    endpoint_path = "api/v1/"
    call = "products/"+product+"/groups"
    
    try:
        json_output = cribl_api_call(baseURL,endpoint_path,call,"GET")
    except HTTPError:
        print ("HTTP error encountered during main call.")
        return
    list_of_groups = []
    
    for item in json_output["items"]:
        list_of_groups.append(item["id"])
    return list_of_groups

def list_sources(baseURL,group="default"):
    """Get's a list of sources back from a specified group"""
    print ("Attempting to get a list of sources back.")
    
    endpoint_path = "api/v1/m/"+group
    call = "/system/inputs"
    
    try:
        json_output = cribl_api_call(baseURL,endpoint_path,call,"GET")
    except HTTPError:
        print ("HTTP error encountered during main call.")
        return
    list_of_sources = []
    
    for item in json_output["items"]:
        list_of_sources.append(item["id"])
    return list_of_sources
    
def list_destinations(baseURL,group="default"):
    """Get's a list of destinations back from a specified group"""
    print ("Attempting to get a list of destinations back.")
    
    endpoint_path = "api/v1/m/"+group
    call = "/system/outputs"
    
    try:
        json_output = cribl_api_call(baseURL,endpoint_path,call,"GET")
    except HTTPError:
        print ("HTTP error encountered during main call.")
        return
    list_of_destinations = []
    
    for item in json_output["items"]:
        list_of_destinations.append(item["id"])
    return list_of_destinations

def list_teams(baseURL):
    """Gets a list of teams back."""
    print ("Attempting to get a list of teams back.")
    
    endpoint_path = "api/v1"
    call = "/system/teams"
    
    try:
        json_output = cribl_api_call(baseURL,endpoint_path,call,"GET")
    except HTTPError:
        print ("HTTP error encountered during main call.")
        return
    list_of_teams = []
    
    for item in json_output["items"]:
        list_of_teams.append(item["id"])
    return list_of_teams

def list_datasets(baseURL):
    """Gets a list of Search Datasets"""
    print ("Attempting to get a list of search datasets.")
    
    endpoint_path = "api/v1/m/default_search"
    call = "/search/datasets"
    
    try:
        json_output = cribl_api_call(baseURL,endpoint_path,call,"GET")
    except HTTPError:
        print ("HTTP error encountered during main call.")
        return
    list_of_datasets = []
    
    for item in json_output["items"]:
        list_of_datasets.append(item["id"])
    return list_of_datasets

def list_workers(baseURL):
    """Gets a list of Workers and Edge Nodes"""
    print ("Attempting to get a list of Workers and Edge nodes.")
    
    endpoint_path = "api/v1"
    call = "/master/workers"
    
    try:
        json_output = cribl_api_call(baseURL,endpoint_path,call,"GET")
    except HTTPError:
        print ("HTTP error encountered during main call.")
        return
    list_of_workers = []
    
    for item in json_output["items"]:
        list_of_workers.append([item["id"],item["group"],item["info"]["cribl"]["distMode"]])
    return list_of_workers

def get_host_metadata(baseURL,guid):
    """Gets a the host metadata structure"""
    print ("Attempting to get host metadata")
    
    endpoint_path = "api/v1/w/"+guid
    call = "/edge/metadata"
    
    try:
        json_output = cribl_api_call(baseURL,endpoint_path,call,"GET")
    except HTTPError:
        print ("HTTP error encountered during main call.")
        return
    metadata = []
    
    for item in json_output["items"]:
        metadata.append(item)
    return metadata
    
def list_notifications(baseURL):
    """Gets a list of notifications back."""
    print ("Attempting to get a list of notifications back.")
    
    endpoint_path = "api/v1"
    call = "/notifications"
    
    try:
        json_output = cribl_api_call(baseURL,endpoint_path,call,"GET")
    except HTTPError:
        print ("HTTP error encountered during main call.")
        return
    list_of_notifications = []
    
    for item in json_output["items"]:
        list_of_notifications.append(item["id"])
    return list_of_notifications

def get_notification(baseURL,notificationID):
    """Gets a named notification back"""
    print ("Attempting to get a notification by ID")
    
    endpoint_path = "api/v1"
    call = "/notifications/" + escape(notificationID)
    
    try:
        json_output = cribl_api_call(baseURL,endpoint_path,call,"GET")
    except HTTPError:
        print ("HTTP error encountered during main call.")
        return
    
    return (json_output["items"][0])
  
def get_pipeline(baseURL,group="default",pipeline="main"):
    """Gets a named pipeline back from a specific group"""
    print ("Attempting to get a pipeline back.")
    
    endpoint_path = "api/v1/m/"+group
    call = "/pipelines/"+pipeline
    
    try:
        json_output = cribl_api_call(baseURL,endpoint_path,call,"GET")
    except HTTPError:
        print ("HTTP error encountered during main call.")
        return

    print ("Writing output pipeline to pipeline.json")
    pipeline_file = open("pipeline.json","w")
    pipeline_file.write(json.dumps(json_output["items"][0]))
    pipeline_file.close()
    print ("File write operation completed")

def update_pipeline(baseURL,group="default",pipeline="main"):
    """Makes an API call to update a pipeline to match whatever is in the local pipeline.json file."""
    #Attempt to open pipeline.json and display warning if not found
    try:
        pipeline_file = open("pipeline.json")
        pipeline_data = json.load(pipeline_file)
        pipeline_file.close()
    except FileNotFoundError:
        print ("The Pipeline.json file was not found in the current folder. Please create this file using getpipeline.")
        return
    except json.decoder.JSONDecodeError:
        print ("The Pipeline.json file was not formatted as valid JSON. Please create this file using getpipeline.")
        return
    
    endpoint_path = "api/v1/m/"+group
    call = "/pipelines/"+pipeline
    
    raw_pipeline_data = json.dumps(pipeline_data)
    
    try:
        json_output = cribl_api_call(baseURL,endpoint_path,call,"PATCH",raw_pipeline_data)
    except HTTPError:
        print ("HTTP error encountered during main call.")
        return

def create_pipeline(baseURL,group,pipeline):
    """Makes an API call to create a new pipeline from the local pipeline.json file."""
    #Attempt to open pipeline.json and display warning if not found
    try:
        pipeline_file = open("pipeline.json")
        pipeline_data = json.load(pipeline_file)
        pipeline_file.close()
    except FileNotFoundError:
        print ("The Pipeline.json file was not found in the current folder. Please create this file using getpipeline.")
        return
    except json.decoder.JSONDecodeError:
        print ("The Pipeline.json file was not formatted as valid JSON. Please create this file using getpipeline.")
        return
    
    endpoint_path = "api/v1/m/"+group
    call = "/pipelines/"
    
    raw_pipeline_data = json.dumps(pipeline_data)
    
    try:
        json_output = cribl_api_call(baseURL,endpoint_path,call,"POST",raw_pipeline_data)
    except HTTPError:
        print ("HTTP error encountered during main call.")
        return

def load_config():
    """Loads configuration information from config.json"""
    try:
        configfile = open("config.json","r")
    except FileNotFoundError as e:
        print ("Config file was not found. Use --reset to create the missing file. Error was:",e)
        sys.exit("Program end")
    try:
        configdata = json.load(configfile)
        prod_id = configdata["PROD_WORKSPACE_ID"]
        dev_id = configdata["DEV_WORKSPACE_ID"]
        org_id = configdata["ORG_ID"]
        return (prod_id,dev_id,org_id)
        configfile.close()
    except json.decoder.JSONDecodeError as e:
        print ("JSON Decode Error whilst getting config file. Use --reset to reset the config file. Error was:",e)
        sys.exit("Program end")

def mirror_workspace(src_workspace_ID,dst_workspace_sID):
    """Reviews both workspaces before copying over all the pipelines. Moves content from source to destination."""
    
    print ("Starting mirror from:",src_workspace_ID,"to:",dst_workspace_sID)   
    Source_Base_URL = "https://"+escape(src_workspace_ID)+"-"+escape(ORG_ID)+".cribl.cloud/"
    Dest_Base_URL = "https://"+escape(dst_workspace_sID)+"-"+escape(ORG_ID)+".cribl.cloud/"
    print ("URLS are:",Source_Base_URL," and:",Dest_Base_URL)
        
    print ("Getting Source workspace worker groups")
    src_worker_groups = list_groups(Source_Base_URL,"stream")
    print ("Getting Destination workspace worker groups")
    dst_worker_groups = list_groups(Dest_Base_URL,"stream")  
    
    # We've now collected a list for worker groups in both workspaces.
    print ("Source workspace groups:",src_worker_groups) 
    print ("Destination workspace Groups:",dst_worker_groups)
    
    # We now wish to note the list of groups to copy
    worker_groups_to_copy = []
    for worker_group in src_worker_groups:
        if worker_group in dst_worker_groups and worker_group != "default" and worker_group != "defaultHybrid":
            #print ("Wish to copy content for Worker group:",worker_group)
            worker_groups_to_copy.append(worker_group)
    
    print ("Full list to copy is:",worker_groups_to_copy)
    
    # For each worker group we wish to copy, list pipelines
    for worker_group in worker_groups_to_copy:
        
        # Get source workspace pipelines for worker group
        src_pipelines = list_pipelines(Source_Base_URL,worker_group)

        #Get destination workspace pipelines for worker group
        dst_pipelines = list_pipelines(Dest_Base_URL,worker_group)
            
        print ("Source workspace pipelines are:",src_pipelines)
        print ("Destination workspace pipelines are:",dst_pipelines)
        
        # For each pipeline, determine whether the pipeline needs building or just updating.
        pipelines_to_build = []
        pipelines_to_update = []
        
        for pipeline in src_pipelines:
            # Ignore basic pipelines and exclude packs.
            if pipeline in ["devnull", "main", "passthru", "cribl_metrics_rollup"] or pipeline[0:5] == "pack:":
                continue
            if pipeline not in dst_pipelines:
                pipelines_to_build.append(pipeline)
            elif pipeline in dst_pipelines:
                pipelines_to_update.append(pipeline)
        
        print ("Pipelines to build:",pipelines_to_build)
        print ("Pipelines to update:",pipelines_to_update)
        #Starting the create and update process.
        for pipeline in pipelines_to_build:
            get_pipeline(Source_Base_URL,worker_group,pipeline)
            create_pipeline(Dest_Base_URL,worker_group,pipeline)
        for pipeline in pipelines_to_update:
            get_pipeline(Source_Base_URL,worker_group,pipeline)
            update_pipeline(Dest_Base_URL,worker_group,pipeline)
        print ("Mirror process complete for worker group:",worker_group)

def get_user_confirmation():
    """This function displays a warning to a user. Returns true after explicit approval granted."""
    print ("*"*60)
    print("Warning: You have issued a instruction which may lead to overwriting a large amount of data and/or lead to disruptive operations.")
    print("Please read the following notices:")
    print("1. You should warn other Cribl.Cloud users before proceeding.")
    print("2. You must acknowledge that this tool will not be able to reverse this change.")
    print("3. Please contact program author if help requested.")
    print ("*"*60)
    user_choice=input("Do you wish to proceed (y)es or (n)o?:")
    if user_choice[0:1] == "y":
        return True
    else:
        return False
    
# Main program start
# First requirement is to load config information if possible to form the base urls
# Key reference: https://docs.cribl.io/api-reference/#api-ref-cloud-base-url
PROD_WORKSPACE_ID, DEV_WORKSPACE_ID, ORG_ID = load_config()
BASE_URL = "https://"+PROD_WORKSPACE_ID+"-"+ORG_ID+".cribl.cloud/"
DEV_URL = "https://"+DEV_WORKSPACE_ID+"-"+ORG_ID+".cribl.cloud/"

# This whole section uses argparse https://docs.python.org/3/library/argparse.html

parser = argparse.ArgumentParser(description="A Cribl CLI tool for making API requests", epilog="For further help, please speak to author (Robert Calvert) on Cribl Community Slack.")

group1 = parser.add_argument_group('Control options', "Program control options for CLI")
group1.add_argument("-t", "--token",action="store_true", required=False,help="Get a new bearer token")
group1.add_argument("-r", "--reset",action="store_true", required=False,help="Resets bearer, config and secret file.")
group1.add_argument("-c", "--clear",action="store_true", required=False,help="Clears bearer token file and secrets value.")
group1.add_argument("-v", "--verbosity",action="store_true", default=False, required=False,help="Sets verbosity on to aid debugging.")
group1.add_argument("-w", "--workspace", action="store", nargs="?",default="main", required=False, help="Select workspace.", metavar="Workspace")

group2 = parser.add_argument_group('Main options', "Main progam options to interact with Cribl.Cloud. References are case sensitive.")
group2.add_argument("-g", "--listgroups", action="store", nargs="?", const="stream", choices=['stream','edge'],required=False,help="List groups for a product (stream/edge).",metavar="Product")
group2.add_argument("-l", "--listpipelines", action="store",nargs='?',const="default", required=False,help="List pipelines for a workergroup.",metavar="WorkerGroup")
group2.add_argument("-s", "--listsources", action="store",nargs='?',const="default", required=False,help="List sources for a workergroup.",metavar="WorkerGroup")
group2.add_argument("-d", "--listdestinations", action="store",nargs='?',const="default", required=False,help="List destinations for a workergroup.",metavar="WorkerGroup")
group2.add_argument("--listteams", action="store_true", required=False, help="List teams in an Organization")
group2.add_argument("--listworkers", action="store_true", required=False, help="List workers in an Workspace")
group2.add_argument("--gethostmetadata", action="store", nargs=1, required=False, help="Get metadata for an Edge node.",metavar=("EdgeGUID"))
group2.add_argument("--listnotifications", action="store_true", required=False, help="List notifications in a Workspace")
group2.add_argument("--getnotification", action="store", nargs=1, required=False, help="Get a notification object.",metavar=("NotificationID"))
group2.add_argument("--listdatasets", action="store_true", required=False, help="List search datasets in a Workspace")
group2.add_argument("-p", "--getpipeline", action="store", nargs=2, required=False, help="Get a pipeline from a worker group.",metavar=("WorkerGroup","Pipeline"))
group2.add_argument("-u", "--updatepipeline", action="store", nargs=2, required=False, help="Update a pipeline into a worker group.",metavar=("WorkerGroup","Pipeline"))

group3 = parser.add_argument_group('Complex options', "Advanced progam options to interact with Cribl.Cloud. References are case sensitive.")
group3.add_argument("-m", "--mirror", action="store", nargs=2, required=False, help="Mirror one workspace into another.", metavar=("SourceWorkspace","DestinationWorkspace"))

args = parser.parse_args()

# args.verbosity is the parameter for aiding debuging.
if (args.verbosity):
    print ("Passed Arguments to program are:",args)

# Forming new URL base dependent on workspace selection
chosen_base_url = "https://"+escape(args.workspace)+"-"+ORG_ID+".cribl.cloud/"

# Main conditional section responding to arguments being passed.

if (args.token is True):
    print ("Requesting new bearer token.")
    try:
        new_bearer_token = request_bearer_token(args.verbosity)
    except:
        sys.exit()
    write_bearer_token_file(new_bearer_token)
    print ("Bearer token successfully created")
elif (args.reset is True):
    print ("Reseting files (Secret, bearer and config).")
    reset_secret_file()
    print ("Secret file was reset.")
    reset_bearer_file()
    print ("Bearer file was reset.")
    reset_config_file()
    print ("Config file was reset.")
elif (args.clear is True):
    print ("Preparing to clear bearer token and secret value.")
    reset_bearer_file()
    print ("Bearer file was reset.")
    clear_secret_file()
    print ("Secret file was cleared.")
elif (args.listpipelines is not None):
    if (args.verbosity):
        print ("Listing Pipelines for workgroup:",args.listpipelines)
    print(list_pipelines(chosen_base_url,args.listpipelines))
    if (args.verbosity):
        print ("Completing list pipelines")
elif (args.listgroups is not None):
    if (args.verbosity):
        print ("Listing groups for product:",args.listgroups)
    print(list_groups(chosen_base_url,args.listgroups))
    if (args.verbosity):
        print ("Completing list groups")
elif (args.listsources is not None):
    if (args.verbosity):
        print ("Listing sources for group:",args.listsources)
    print(list_sources(chosen_base_url,args.listsources))
    if (args.verbosity):
        print ("Completed list sources")
elif (args.listdestinations is not None):
    if (args.verbosity):
        print ("Listing destinations for group:",args.listdestinations)
    print(list_destinations(chosen_base_url,args.listdestinations))
    if (args.verbosity):
        print ("Completed list destinations")
elif (args.listteams is True):
    if (args.verbosity):
        print ("Listing teams for provided Organization.")
    print(list_teams(chosen_base_url))
    if (args.verbosity):
        print ("Completed list teams")
elif (args.listdatasets is True):
    if (args.verbosity):
        print ("Listing datasets for provided Workspace.")
    print(list_datasets(chosen_base_url))
    if (args.verbosity):
        print ("Completed list datasets")
elif (args.listworkers is True):
    if (args.verbosity):
        print ("Listing workers/Edge Nodes for provided Workspace.")
    print(list_workers(chosen_base_url))
    if (args.verbosity):
        print ("Completed list workers")
elif (args.gethostmetadata is not None):
    if (args.verbosity):
        print ("Getting host metadata for:",args.gethostmetadata)
    print(get_host_metadata(chosen_base_url,args.gethostmetadata[0]))
    if (args.verbosity):
        print ("Completed get metadata for host")
elif (args.listnotifications is True):
    if (args.verbosity):
        print ("Listing notifications for provided workspace.")
    print(list_notifications(chosen_base_url))
    if (args.verbosity):
        print ("Completed list notifications")
elif (args.getnotification is not None):
    if (args.verbosity):
        print ("Getting notification:",args.getnotification[0],"Workspace:",args.workspace)
    print(get_notification(chosen_base_url,args.getnotification[0]))
    if (args.verbosity):
        print ("Completed get notification")
elif (args.getpipeline is not None):
    if (args.verbosity):
        print ("Getting pipeline in group:",args.getpipeline[0],"Pipeline:",args.getpipeline[1])
    get_pipeline(chosen_base_url,args.getpipeline[0],args.getpipeline[1])
    if (args.verbosity):
        print ("Completed get pipeline")
elif (args.updatepipeline is not None):
    if (args.verbosity):
        print ("Updating pipeline in group:",args.updatepipeline[0],"Pipeline:",args.updatepipeline[1])
    update_pipeline(chosen_base_url,args.updatepipeline[0],args.updatepipeline[1])
    if (args.verbosity):
        print ("Completed update pipeline")    
elif (args.mirror is not None):
    print ("Noted mirror instruction - Warning this could lead to loss of work.")
    print ("Preparing to mirror workspace:",args.mirror[0],"into:",args.mirror[1])
    if get_user_confirmation():
        mirror_workspace(args.mirror[0],args.mirror[1])
        print ("Completed mirror between workspaces.")
    else:
        print ("No action taken for mirror instruction.")

sys.exit("End of python program")
