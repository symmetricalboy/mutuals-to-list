import os
import time
from datetime import datetime
from dotenv import load_dotenv
from atproto import Client, models

def load_credentials():
    load_dotenv()
    handle = os.environ.get("BSKY_HANDLE")
    password = os.environ.get("BSKY_PASSWORD")
    if not handle or not password:
        raise ValueError("BSKY_HANDLE and BSKY_PASSWORD must be set in .env")
    return handle, password

def get_all_followers(client, handle):
    print("Fetching followers...")
    followers = []
    cursor = None
    while True:
        response = client.get_followers(actor=handle, cursor=cursor, limit=100)
        followers.extend(response.followers)
        cursor = response.cursor
        if not cursor:
            break
    return {f.did: f for f in followers}

def get_all_following(client, handle):
    print("Fetching following...")
    following = []
    cursor = None
    while True:
        response = client.get_follows(actor=handle, cursor=cursor, limit=100)
        following.extend(response.follows)
        cursor = response.cursor
        if not cursor:
            break
    return {f.did: f for f in following}

def get_mutuals(followers, following):
    mutual_dids = set(followers.keys()).intersection(set(following.keys()))
    mutuals = {did: followers[did] for did in mutual_dids}
    return mutuals

def get_or_create_mutuals_list(client, handle):
    list_name = f"{handle}'s mutuals"
    
    # 1. Fetch all lists for the user
    lists_response = client.app.bsky.graph.get_lists(params={'actor': handle})
    for lst in lists_response.lists:
        if lst.name == list_name:
            print(f"Found existing list: {list_name}")
            return lst.uri, False
    
    # 2. If not found, create it
    print(f"Creating list: {list_name}")
    list_data = {
        'name': list_name,
        'description': 'A list of mutual followers, synced automatically.',
        'purpose': 'app.bsky.graph.defs#curatelist',
        'createdAt': client.get_current_time_iso()
    }
    
    response = client.com.atproto.repo.create_record(
        models.ComAtprotoRepoCreateRecord.Data(
            repo=client.me.did,
            collection='app.bsky.graph.list',
            record=list_data
        )
    )
    return response.uri, True

def get_list_members(client, list_uri):
    members = {}
    cursor = None
    while True:
        response = client.app.bsky.graph.get_list(params={'list': list_uri, 'cursor': cursor, 'limit': 100})
        for item in response.items:
            members[item.subject.did] = {
                'uri': item.uri,
                'subject_did': item.subject.did
            }
        cursor = response.cursor
        if not cursor:
            break
    return members

def sync_mutuals_list(client, handle, list_uri, mutuals, list_members):
    mutual_dids = set(mutuals.keys())
    member_dids = set(list_members.keys())
    
    to_add = mutual_dids - member_dids
    to_remove = member_dids - mutual_dids
    
    print(f"Found {len(mutuals)} mutuals. List has {len(list_members)} members.")
    print(f"Adding {len(to_add)} users. Removing {len(to_remove)} users.")
    
    # Add new mutuals
    for did in to_add:
        print(f"Adding user {did} to list...")
        client.com.atproto.repo.create_record(
            models.ComAtprotoRepoCreateRecord.Data(
                repo=client.me.did,
                collection='app.bsky.graph.listitem',
                record=models.AppBskyGraphListitem.Record(
                    subject=did,
                    list=list_uri,
                    created_at=client.get_current_time_iso()
                )
            )
        )
        
    # Remove users who are no longer mutuals
    for did in to_remove:
        print(f"Removing user {did} from list...")
        member_info = list_members[did]
        # Extract rkey from the record's URI
        # URI format: at://did:plc:.../app.bsky.graph.listitem/RECORD_RKEY
        rkey = member_info['uri'].split('/')[-1]
        client.com.atproto.repo.delete_record(
            models.ComAtprotoRepoDeleteRecord.Data(
                repo=client.me.did,
                collection='app.bsky.graph.listitem',
                rkey=rkey
            )
        )

def main():
    handle, password = load_credentials()
    client = Client()
    print("Logging in...")
    client.login(handle, password)
    
    # Run indefinitely
    while True:
        try:
            print(f"\n--- Starting sync cycle at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ---")
            
            followers = get_all_followers(client, handle)
            following = get_all_following(client, handle)
            mutuals = get_mutuals(followers, following)
            
            list_uri, just_created = get_or_create_mutuals_list(client, handle)
            
            if just_created:
                print("List was just created. Skipping member fetch since AppView takes a moment to index.")
                list_members = {}
            else:
                list_members = get_list_members(client, list_uri)
            
            sync_mutuals_list(client, handle, list_uri, mutuals, list_members)
            
            print("Sync cycle complete. Waiting 5 minutes...")
            time.sleep(300)
            
        except Exception as e:
            print(f"An error occurred: {e}")
            print("Retrying in 1 minute...")
            time.sleep(60)

if __name__ == "__main__":
    main()
