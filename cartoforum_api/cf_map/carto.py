import os
import sys
sys.path.append(os.getenv('cf_home'))
from flask import session, render_template, request, jsonify, Blueprint
from cartoforum_api.orm_classes import sess, Users, Post, Votes
from cartoforum_api.core import cur, pgconnect
import datetime
from urllib.parse import urlparse, unquote


carto = Blueprint('carto', __name__)

@carto.route('/_save_object', methods=['POST', 'GET'])
def save_object():
    geom = request.args.get('jsonshp', 0, type=str)
    geom = unquote(geom)
    
    cur.execute("INSERT INTO mapobjects (geom, groupid, userid, date) VALUES (ST_GeomFromText('GEOMETRYCOLLECTION({})',3857), {}, {}, "
                "'{}');".format(geom, session['groupid'], session['userid'], datetime.datetime.utcnow()))
    pgconnect.commit()
    query = cur.execute("SELECT gid FROM mapobjects WHERE userid = {0} AND date = (SELECT max(date) "
                        "FROM mapobjects WHERE userid = {0});".format(session['userid']))
    response = cur.fetchall()
    for row in response:
        oid = row[0]
    
    return jsonify(objid=oid, userid=session['userid'], groupid=session['groupid'])


@carto.route('/_zoom_to', methods=['GET'])
def zoom_to():
    bbox = ''
    objid = request.args.get('objid', 0, type=int)
    cur.execute("Select ST_xmin(ST_Envelope(geom)), ST_ymin(ST_Envelope(geom)), ST_xmax(ST_Envelope(geom)), "
                "ST_ymax(ST_Envelope(geom)) from mapobjects where gid={}".format(objid))
    response = cur.fetchall()
    for row in response:
        bbox = "{}, {}, {}, {}".format(row[0], row[1], row[2], row[3])
    return jsonify(bounds=bbox)


@carto.route('/discovery', methods=['POST'])
def go_to_disc():
    return render_template('discovery.html')


@carto.route('/viewmap', methods=['GET'])
def readonly_view():
    # detect if someone is logged in. if the group is open, pass that info to the interface
    # prompt the user. you can join this group
    session['groupid'] = groupid = request.args.get('group', 0, type=int)
    cur.execute("SELECT groupname,bounds,opengroup from groups where groupid = {}".format(groupid))
    response = cur.fetchall()
    for row in response:
        groupname = row[0]
        bounds = row[1]
        opengroup = row[2]
    if 'userid' in session and session['userid']:
        userid = session['userid']
    else:
        userid = 0
    return render_template('map.html',
                           groupid=groupid,
                           groupname=groupname,
                           bounds=bounds,
                           userid=userid,
                           open=opengroup,
                           basemap=0,
                           color=0)


@carto.route('/_discovery_popup')
def discovery_popup():
    import config
    from requests.auth import HTTPBasicAuth
    import requests
    onlineresource = request.args.get('url')
    parsed = urlparse(onlineresource)
    host = parsed.netloc
    if host not in  ["localhost", "cartoforum.com"]:
        return f"Host {host} not allowed"
    r = requests.get(onlineresource, auth=HTTPBasicAuth(config.argoomapusername, config.argoomappassword))
    return r.text

def update_object_stats(objid):
    # get the replies for the posts
    obj_score = 0
    for p in sess.query(Post).filter_by(objectid=objid):
        obj_score += 1
        obj_score += sess.query(Post).filter_by(responseto=p.postid).count()
        obj_score += sess.query(Votes).filter_by(postid=p.postid).count()
    cur.execute("UPDATE mapobjects SET score = {} WHERE gid = {}".format(obj_score, objid))
    pgconnect.commit()
    cur.execute("SELECT min(score), max(score) from mapobjects where groupid = {}".format(session['groupid']))


    response = cur.fetchall()
    for row in response:
        # return {"max": row[1], "min": row[0], "objscore": obj_score, "num": obj_score - row[0], "denom": row[1]-row[0], "total": float(5)/6}
        score_range = float(row[1]) - float(row[0])
        score_ind = 0.5 if score_range == 0 else (float(obj_score) - float(row[0])) / score_range
        cur.execute("UPDATE mapobjects SET score = {} WHERE gid = {}".format(score_ind, objid))

    pgconnect.commit()
    return score_ind

@carto.route('/map', methods=['POST','GET'])
def go_to_group():
    try:
        groupid = int(request.form['groupid'])
    except:
        groupid = int(session['groupid'])
    session['groupid'] = groupid
    cur.execute("SELECT groupname,bounds from groups where groupid = {}".format(groupid))
    response = cur.fetchall()
    for row in response:
        groupname = row[0]
        bounds = row[1]
    # Check for group membership, return group name and bounds and username
    pgconnect.commit()
    user = sess.query(Users).filter_by(userid=session['userid']).one()
    username = user.username
    basemap = user.basemap or 0
    color = user.color or 0
    # TODO: check that user is a member of group
    return render_template('map.html',
                           groupid=groupid,
                           userid=session['userid'],
                           username=username,
                           basemap=basemap,
                           color=color,
                           groupname=groupname,
                           bounds=bounds
                           )