import hashlib
import json
import math
from typing import Dict, List, Any
from web3 import Web3
from py_ecc.bn128 import G1, multiply, add, eq, neg
from zkp_lib import ZeroKnowledgeProof
from federated_learning import FederatedLearningEngine
from metaverse_sdk import AvatarInteractionEngine


class MetaHealthChain:
    def __init__(self, blockchain_provider: str, network_nodes: List[str]):
        """
        Initialize MetaHealth Chain with blockchain and network configuration
        """
        self.w3 = Web3(Web3.HTTPProvider(blockchain_provider))
        self.nodes = network_nodes
        self.zkp = ZeroKnowledgeProof()
        self.fl_engine = FederatedLearningEngine()
        self.avatar_engine = AvatarInteractionEngine()

    def tokenize_health_data(self, patient_data: Dict[str, Any]) -> str:
        """Generate Non-Fungible Health Token (NFHT)."""
        serialized_data = json.dumps(patient_data, sort_keys=True)
        nfht = hashlib.sha256(serialized_data.encode()).hexdigest()
        return nfht

    def validate_consensus(self, nfht: str) -> bool:
        """Simulate PBFT consensus validation with integer threshold and debug output."""
        validation_results = []
        debug_info = []
        for node in self.nodes:
            ok, info = self._node_validate(node, nfht, debug=True)
            validation_results.append(ok)
            debug_info.append(info)

        # require at least ceil(2/3 * N) nodes to agree
        consensus_threshold = math.ceil(len(self.nodes) * 2 / 3)
        # debug print to help troubleshooting
        print("Node validation details:", debug_info)
        print(f"Agreements: {sum(validation_results)} / {len(self.nodes)} (required {consensus_threshold})")
        return sum(validation_results) >= consensus_threshold

    def _node_validate(self, node: str, nfht: str, debug: bool = False):
        """Individual node validation subroutine (simulated).

        Returns (bool, debug_str). Current simulation accepts nodes when
        int(hash,16) % 100 < 70 (70% simulated acceptance rate).
        """
        h = hashlib.sha256(node.encode() + nfht.encode()).hexdigest()
        # simple simulated acceptance probability (adjust as needed)
        accept = (int(h, 16) % 100) < 70
        info = f"{node}: prefix={h[:4]} accept={accept}"
        if debug:
            return accept, info
        return accept

    def encrypt_data(self, data: Dict[str, Any], public_key: str) -> bytes:
        """Encrypt health data using stub EC encryption."""
        serialized_data = json.dumps(data).encode()
        return self.zkp.encrypt(serialized_data, public_key)

    def generate_zero_knowledge_proof(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a dummy zero-knowledge proof."""
        return self.zkp.generate_proof(data)

    def avatar_interaction_handler(self, avatar1: Dict, avatar2: Dict, data_context: Dict) -> bool:
        """Handle secure avatar interactions."""
        interaction_proof = self.generate_zero_knowledge_proof(data_context)
        return self.avatar_engine.validate_interaction(avatar1, avatar2, interaction_proof)

    def federated_learning_train(self, datasets: List[Dict[str, Any]]) -> Dict:
        """Perform federated learning across distributed datasets."""
        local_models = [self.fl_engine.train_local_model(dataset) for dataset in datasets]
        return self.fl_engine.aggregate_models(local_models)

    def patient_data_access_control(self, nfht: str, user_permissions: List[str]) -> bool:
        """Grant access if user has admin/medical/patient roles."""
        return any(p in user_permissions for p in ['admin', 'medical_staff', 'patient'])


def main():
    blockchain_provider = 'https://mainnet.infura.io/v3/YOUR-PROJECT-ID'
    network_nodes = ['node1.healthcare.net', 'node2.healthcare.net', 'node3.healthcare.net']

    metahealth_chain = MetaHealthChain(blockchain_provider, network_nodes)

    def read_list(prompt_msg: str) -> list:
        s = input(f"{prompt_msg} (comma separated, leave empty for none): ").strip()
        return [item.strip() for item in s.split(',') if item.strip()] if s else []

    id_input = input("Patient ID (default P12345): ").strip() or "P12345"
    blood_type = input("Blood type (default A+): ").strip() or "A+"
    allergies = read_list("Allergies")
    recent_tests = read_list("Recent tests")

    patient_data = {
        'id': id_input,
        'medical_record': {
            'blood_type': blood_type,
            'allergies': allergies,
            'recent_tests': recent_tests
        }
    }

    nfht = metahealth_chain.tokenize_health_data(patient_data)

    if metahealth_chain.validate_consensus(nfht):
        print(f"✅ Data Consensus Validated: {nfht}")
    else:
        print("❌ Consensus Failed")

    user_permissions = ['medical_staff']
    access_granted = metahealth_chain.patient_data_access_control(nfht, user_permissions)
    print(f"🔐 Data Access Granted: {access_granted}")

    model = metahealth_chain.federated_learning_train([{'dataset': 'local1'}, {'dataset': 'local2'}])
    print(f"🧠 Aggregated Model: {model}")


if __name__ == "__main__":
    main()
