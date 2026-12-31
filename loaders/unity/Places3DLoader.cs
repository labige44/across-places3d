// places3d.json in Unity. Copy this file into Assets/. MIT licence.
// https://github.com/labige44/across-places3d
//
// NOT TRIED IN UNITY YET. It compiles and its positions are checked outside of Unity. Try it first with
// examples/8-placement and compare with its expected.json, then tell us: https://github.com/labige44/across-places3d/issues
//
// Needs the package glTFast (com.unity.cloud.gltfast). For compressed models add com.unity.meshopt.decompress and com.unity.cloud.draco.
//
// 1. Write the list of positions, with the models beside it:
//      python3 places3d.py placements places3d.json -o placements.json
// 2. Put placements.json and the models in Assets/StreamingAssets/my-place/.
// 3. Add this component to an empty object, and write "my-place/placements.json" in List.
//
// 1 unit = 1 metre, +X east, +Y up, +Z north.
using System;
using System.Collections.Generic;
using System.IO;
using System.Threading.Tasks;
using GLTFast;
using UnityEngine;

public class Places3DLoader : MonoBehaviour
{
    [Tooltip("Path of the list in StreamingAssets, or a full address")]
    public string list = "my-place/placements.json";

    [Tooltip("Filled when the place is loaded: show these names to your players")]
    public List<string> credits = new List<string>();

    [Serializable]
    public class Thing
    {
        public string id;
        public string url;
        public string node;
        public float[] position; // metres to the east, up, to the south
        public float heading; // degrees, clockwise seen from above
        public float scale;
        public float adjustScale;
        public float adjustHeading;
        public float[] adjustOffset;
        public string license;
        public string[] credits;
    }

    [Serializable]
    public class PlacementList
    {
        public string name;
        public double lat;
        public double lon;
        public Thing[] things;
    }

    // Unity has +Z in front of you when +X is on your right: +Z is the north.
    public static Vector3 ToUnity(float[] p)
    {
        return new Vector3(p[0], p[1], -p[2]);
    }

    // In Unity, a positive turn around Y is clockwise seen from above, like a heading.
    public static Quaternion ToRotation(float heading)
    {
        return Quaternion.Euler(0f, heading, 0f);
    }

    // glTFast turns +X into -X, so its models look to the south-west. Half a turn puts the east back on +X.
    public static readonly Quaternion HalfTurn = Quaternion.Euler(0f, 180f, 0f);

    async void Start()
    {
        await Load();
    }

    public async Task Load()
    {
        string address = list.Contains("://") ? list : Path.Combine(Application.streamingAssetsPath, list).Replace('\\', '/');
        string text = await Read(address);
        if (text == null) return;
        PlacementList place = JsonUtility.FromJson<PlacementList>(text);
        string folder = address.Substring(0, address.LastIndexOf('/') + 1);
        Dictionary<string, GltfImport> files = new Dictionary<string, GltfImport>();
        foreach (Thing thing in place.things)
        {
            if (!string.IsNullOrEmpty(thing.node))
            {
                Debug.LogWarning("places3d: " + thing.id + " is one node of a file, which this loader does not take apart: use the single file of places3d.py assemble");
                continue;
            }
            string file = thing.url.Contains("://") ? thing.url : folder + thing.url;
            GltfImport gltf;
            if (!files.TryGetValue(file, out gltf))
            {
                gltf = new GltfImport();
                bool good = await gltf.Load(file);
                files[file] = good ? gltf : null;
                if (!good) gltf = null;
            }
            if (gltf == null)
            {
                Debug.LogWarning("places3d: " + thing.id + " cannot be opened: " + file);
                continue;
            }

            Transform placed = Child(transform, thing.id); // heading, then place
            placed.localPosition = ToUnity(thing.position);
            placed.localRotation = ToRotation(thing.heading);
            placed.localScale = Vector3.one * thing.scale;

            Transform adjusted = Child(placed, "adjust"); // scale, turn, move
            adjusted.localPosition = ToUnity(thing.adjustOffset);
            adjusted.localRotation = ToRotation(thing.adjustHeading);
            adjusted.localScale = Vector3.one * thing.adjustScale;

            Transform model = Child(adjusted, "model");
            model.localRotation = HalfTurn;
            await gltf.InstantiateMainSceneAsync(model);
            foreach (string credit in thing.credits)
            {
                if (!credits.Contains(credit)) credits.Add(credit);
            }
        }
    }

    static Transform Child(Transform parent, string name)
    {
        Transform child = new GameObject(name).transform;
        child.SetParent(parent, false);
        return child;
    }

    static async Task<string> Read(string address)
    {
        if (!address.Contains("://")) return File.ReadAllText(address);
        using (UnityEngine.Networking.UnityWebRequest request = UnityEngine.Networking.UnityWebRequest.Get(address))
        {
            UnityEngine.Networking.UnityWebRequestAsyncOperation going = request.SendWebRequest();
            while (!going.isDone) await Task.Yield();
            if (request.result == UnityEngine.Networking.UnityWebRequest.Result.Success) return request.downloadHandler.text;
            Debug.LogError("places3d: " + address + ": " + request.error);
            return null;
        }
    }
}
