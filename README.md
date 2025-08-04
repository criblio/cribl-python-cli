# cribl-python-cli
A program to interact with Cribl.Cloud's APIs in a CLI styled fashion to aid automation activities.


# Overview 
This is a python utility script. It works with Cribl.Cloud’s API to issue instructions and exchange information.


## Dependencies and key documentation
This program was first developed on Python 3.12. It will not work with python 2.x.

* Python docs: [Python 3.12 documentation](https://docs.python.org/3.12/index.html)
* Cribl API docs: [Cribl API | Cribl Docs](https://docs.cribl.io/api/) *These docs include authentication examples and API structure*
* Cribl API reference: [Cribl API Reference | Cribl Docs](https://docs.cribl.io/api-reference/) *This is the full list of function calls*

# Main program flow
The program relies on a few files being created in the same directory from which the program runs. These are:

* secrets.json for storing secrets. *Note: Client_ID is required. Client_secret is optional.*
* config.json for storing config information like workspace and org information.
* pipeline.json for storing pipeline config information.
* bearer.json for storing a bearer token generated after authentication.

To get started, a user should perform the following steps:

1. Run the program with the reset option to create the placeholder files (--reset).
2. Create an API credential on Cribl.Cloud.
3. Populate the secrets and config values with the correct items from the API credential.
4. Request a bearer token (--token).

The program has a help option (--help).
