# You need at least python v2.7.9, openssl v1.0.1 (first versions supporting TLSv1.2)
# Tested under Ubuntu 16.04 (has openssl v1.0.2g)
import urllib2
import json
import ssl
import socket
import sys
import certifi  # Added for CA bundle

# Configuration
USERNAME = "your_username"  # Replace with your Rackspace username
API_KEY = "your_api_key"   # Replace with your Rackspace API key
REGION = "LON"             # Specify the region (e.g., "LON", "DFW", "IAD", "ORD", "SYD", "HKG")

# Set identity endpoint based on region
IDENTITY_ENDPOINT = "https://lon.identity.api.rackspacecloud.com/v2.0/tokens" if REGION == "LON" else "https://identity.api.rackspacecloud.com/v2.0/tokens"

def get_auth_token():
    """Authenticate with Rackspace Identity API and return token and Cloud Files endpoint."""
    auth_data = {
        "auth": {
            "RAX-KSKEY:apiKeyCredentials": {
                "username": USERNAME,
                "apiKey": API_KEY
            }
        }
    }
    
    headers = {"Content-Type": "application/json"}
    data = json.dumps(auth_data)
    
    try:
        # Create SSL context with TLS 1.2 and load CA bundle
        context = ssl.SSLContext(ssl.PROTOCOL_TLSv1_2)
        context.verify_mode = ssl.CERT_REQUIRED
        context.check_hostname = True
        context.load_verify_locations(cafile=certifi.where())  # Use certifi CA bundle
        
        request = urllib2.Request(IDENTITY_ENDPOINT, data, headers)
        
        # Make the authentication request
        response = urllib2.urlopen(request, context=context)
        response_data = json.loads(response.read())
        
        # Extract token and service catalog
        token = response_data["access"]["token"]["id"]
        service_catalog = response_data["access"]["serviceCatalog"]
        
        # Find Cloud Files endpoint for the specified region
        for service in service_catalog:
            if service["name"] == "cloudFiles":
                for endpoint in service["endpoints"]:
                    if endpoint["region"] == REGION:
                        return token, endpoint["publicURL"]
        
        raise Exception("Cloud Files endpoint for region {} not found".format(REGION))
    
    except urllib2.HTTPError as e:
        print "HTTP Error: {} - {}".format(e.code, e.reason)
        sys.exit(1)
    except urllib2.URLError as e:
        print "URL Error: {}".format(e.reason)
        sys.exit(1)
    except Exception as e:
        print "Error: {}".format(str(e))
        sys.exit(1)

def list_containers(token, endpoint):
    """List Cloud Files containers using the provided token and endpoint."""
    headers = {"X-Auth-Token": token, "Accept": "application/json"}
    
    try:
        # Create SSL context with TLS 1.2 and load CA bundle
        context = ssl.SSLContext(ssl.PROTOCOL_TLSv1_2)
        context.verify_mode = ssl.CERT_REQUIRED
        context.check_hostname = True
        context.load_verify_locations(cafile=certifi.where())  # Use certifi CA bundle
        
        request = urllib2.Request(endpoint, headers=headers)
        
        # Make the request to list containers
        response = urllib2.urlopen(request, context=context)
        containers = json.loads(response.read())
        
        # Print container names
        print "Containers in region {}:".format(REGION)
        for container in containers:
            print "- {}".format(container["name"])
    
    except urllib2.HTTPError as e:
        print "HTTP Error: {} - {}".format(e.code, e.reason)
        sys.exit(1)
    except urllib2.URLError as e:
        print "URL Error: {}".format(e.reason)
        sys.exit(1)
    except Exception as e:
        print "Error: {}".format(str(e))
        sys.exit(1)

def main():
    # Get authentication token and Cloud Files endpoint
    token, endpoint = get_auth_token()
    print "Authentication successful. Token: {}".format(token)
    print "Cloud Files endpoint: {}".format(endpoint)
    
    # List containers
    list_containers(token, endpoint)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print "\nScript interrupted by user"
        sys.exit(0)
    except Exception as e:
        print "Unexpected error: {}".format(str(e))
        sys.exit(1)
