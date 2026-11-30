using UnityEngine;

namespace Underyard
{
    /// <summary>Keeps a marker quad upright and facing the side-view camera (-Z)
    /// whatever its parent's rotation, with a gentle bob.</summary>
    public sealed class FaceCameraZ : MonoBehaviour
    {
        private Vector3 _local;
        private void Awake() { _local = transform.localPosition; }
        private void LateUpdate()
        {
            transform.rotation = Quaternion.identity;
            var p = transform.parent != null ? transform.parent.position : Vector3.zero;
            transform.position = p + Vector3.up * (_local.y + .06f * Mathf.Sin(Time.time * 3f));
        }
    }
}
