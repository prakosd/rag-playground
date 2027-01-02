# Amazon Bedrock IAM policy (least privilege)

A copy-paste IAM policy that grants **exactly** the Amazon Bedrock models this project
invokes — nothing more — plus a simple procedure for keeping it in sync as models are
added, retired (marked **Legacy**), or swapped. Use it for the task/instance role (ECS,
EC2, Lambda) or the IAM user whose keys you put in `AWS_ACCESS_KEY_ID` /
`AWS_SECRET_ACCESS_KEY`.

The policy below uses **placeholders** for account-specific values (`<AWS_ACCOUNT_ID>`,
`<REGION>`) so nothing confidential is committed — fill them in for your account.

## TL;DR

- The app only ever calls two runtime actions: `bedrock:InvokeModel` and
  `bedrock:InvokeModelWithResponseStream` (the latter also authorises the streaming
  **Converse** path used on Steps 4–5). No Bedrock control-plane permissions are needed.
- Two resource shapes cover everything: **in-Region foundation models** (plain ids like
  `qwen.*`) and **geographic cross-Region inference profiles** (`apac.*`, which also need
  the underlying foundation model granted in *all* routed Regions — see below).
- When the model list changes, update this policy **and** the catalog together (see
  [Updating the policy](#updating-the-policy-when-models-change)). The catalog is the
  single source of truth for which ids are callable.

## Where the model list comes from (single source of truth)

This policy must match the Bedrock models the app actually offers. Those come from three
files — keep the policy aligned with them:

| What | File |
|---|---|
| Embedding models (Titan is the Bedrock one) | [`../src/vector_indexer/embeddings/titan.py`](../src/vector_indexer/embeddings/titan.py) · [`catalog.py`](../src/vector_indexer/embeddings/catalog.py) |
| Callable chat / auxiliary models | [`../src/rag_engine/catalog.py`](../src/rag_engine/catalog.py) |
| Which of those the UI shows (filtered by size band) | [`../apps/streamlit/config/model_pricing.yaml`](../apps/streamlit/config/model_pricing.yaml) + the `*_SIZE_BANDS` / `*_MODELS` keys in [`../.env.defaults`](../.env.defaults) |

A model is callable only if it exists in the `rag_engine` / `vector_indexer` catalog; it is
*shown* only if it is also in `model_pricing.yaml` within an enabled size band. The table in
[Current model → required IAM resources](#current-model--required-iam-resources) lists the
default set so you can see at a glance what the policy covers.

## Two ARN shapes you need to know

Bedrock model ids map to IAM resources in one of two ways, depending on whether the id has
a **geographic prefix** (`apac.`, `us.`, `eu.`, `in.`):

1. **In-Region foundation model** — a plain id such as `amazon.titan-embed-text-v2:0` or
   `qwen.qwen3-32b-v1:0`. One ARN, pinned to the Region you run in:

   ```
   arn:aws:bedrock:<REGION>::foundation-model/<model-id>
   ```

   Note the empty account field (`:::`) — foundation-model ARNs have **no account id**.

2. **Geographic cross-Region inference profile** — a prefixed id such as
   `apac.amazon.nova-lite-v1:0`. Bedrock routes the call across Regions in the geography,
   so AWS evaluates **three** resources: the profile, the foundation model in the source
   Region, **and** the foundation model in every destination Region. A least-privilege
   grant therefore needs **two** things:

   - the inference-profile ARN (account-scoped, pinned to your source Region):

     ```
     arn:aws:bedrock:<REGION>:<AWS_ACCOUNT_ID>:inference-profile/<profile-id>
     ```

   - the underlying foundation model at Region `*`, scoped by the
     `bedrock:InferenceProfileArn` condition so it only applies when invoked *through* that
     profile:

     ```
     arn:aws:bedrock:*::foundation-model/<base-model-id>   (Condition: bedrock:InferenceProfileArn = the profile ARN)
     ```

   **Keep the `*` Region here** — the geographic profile can route to any Region in its
   geography, and the condition key (not the Region) is what keeps the grant tight. This
   is the pattern AWS documents for geographic cross-Region inference.

## The policy (fill in the placeholders)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "BedrockInRegionInvoke",
      "Effect": "Allow",
      "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
      "Resource": [
        "arn:aws:bedrock:<REGION>::foundation-model/amazon.titan-embed-text-v2:0",
        "arn:aws:bedrock:<REGION>::foundation-model/qwen.qwen3-32b-v1:0",
        "arn:aws:bedrock:<REGION>::foundation-model/nvidia.nemotron-nano-3-30b",
        "arn:aws:bedrock:<REGION>::foundation-model/openai.gpt-oss-20b-1:0",
        "arn:aws:bedrock:<REGION>::foundation-model/openai.gpt-oss-120b-1:0"
      ]
    },
    {
      "Sid": "BedrockGeographicInferenceProfiles",
      "Effect": "Allow",
      "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
      "Resource": [
        "arn:aws:bedrock:<REGION>:<AWS_ACCOUNT_ID>:inference-profile/apac.amazon.nova-micro-v1:0",
        "arn:aws:bedrock:<REGION>:<AWS_ACCOUNT_ID>:inference-profile/apac.amazon.nova-lite-v1:0"
      ]
    },
    {
      "Sid": "BedrockFoundationModelsViaGeographicProfiles",
      "Effect": "Allow",
      "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
      "Resource": [
        "arn:aws:bedrock:*::foundation-model/amazon.nova-micro-v1:0",
        "arn:aws:bedrock:*::foundation-model/amazon.nova-lite-v1:0"
      ],
      "Condition": {
        "StringEquals": {
          "bedrock:InferenceProfileArn": [
            "arn:aws:bedrock:<REGION>:<AWS_ACCOUNT_ID>:inference-profile/apac.amazon.nova-micro-v1:0",
            "arn:aws:bedrock:<REGION>:<AWS_ACCOUNT_ID>:inference-profile/apac.amazon.nova-lite-v1:0"
          ]
        }
      }
    }
  ]
}
```

Replace the placeholders before applying:

| Placeholder | Meaning | Project default |
|---|---|---|
| `<AWS_ACCOUNT_ID>` | Your 12-digit AWS account id (appears only in inference-profile ARNs). | *your account — keep out of source control* |
| `<REGION>` | The Region the app runs in; set `AWS_REGION` to the same value. | `ap-southeast-2` (Sydney) |

> The `*` in the third statement's `Resource` is **not** a placeholder — leave it as `*`
> (see [shape 2 above](#two-arn-shapes-you-need-to-know)).

## Current model → required IAM resources

The default shipped configuration (size bands `XS,Small`) offers these Bedrock models. Each
row maps a callable id to the statement(s) that must grant it:

| Model id (what the app sends) | Used for | Shape | Granted by |
|---|---|---|---|
| `amazon.titan-embed-text-v2:0` | Embedding (default) | in-Region | `BedrockInRegionInvoke` |
| `qwen.qwen3-32b-v1:0` | Chat | in-Region | `BedrockInRegionInvoke` |
| `nvidia.nemotron-nano-3-30b` | Chat | in-Region | `BedrockInRegionInvoke` |
| `openai.gpt-oss-20b-1:0` | Chat | in-Region | `BedrockInRegionInvoke` |
| `openai.gpt-oss-120b-1:0` | Chat | in-Region | `BedrockInRegionInvoke` |
| `apac.amazon.nova-micro-v1:0` | Chat + default auxiliary | `apac.*` profile | `BedrockGeographicInferenceProfiles` **+** `BedrockFoundationModelsViaGeographicProfiles` (base: `amazon.nova-micro-v1:0`) |
| `apac.amazon.nova-lite-v1:0` | Default chat | `apac.*` profile | `BedrockGeographicInferenceProfiles` **+** `BedrockFoundationModelsViaGeographicProfiles` (base: `amazon.nova-lite-v1:0`) |

OpenAI-API models (`gpt-4o-mini`, `gpt-4o`, …) and the local `all-MiniLM-L6-v2` embedder
need **no** Bedrock permission — they use `OPENAI_API_KEY` or run offline.

## Updating the policy when models change

When you change which models the app offers, update this policy in the same change. Decide
the shape from the model id, then edit the matching statement:

### Add an in-Region model (plain id, no geographic prefix)

1. Confirm the exact id on the model card, or via
   `aws bedrock list-foundation-models --region <REGION>`.
2. Add `arn:aws:bedrock:<REGION>::foundation-model/<model-id>` to the `Resource` list of
   **`BedrockInRegionInvoke`**.
3. Enable the model under **Bedrock → Model access** in `<REGION>`.

### Add a cross-Region / geographic-profile model (`apac.` / `us.` / `eu.` / `in.` prefix)

1. Confirm the profile id and its **underlying** foundation-model id via
   `aws bedrock list-inference-profiles --region <REGION>`.
2. Add the profile ARN
   `arn:aws:bedrock:<REGION>:<AWS_ACCOUNT_ID>:inference-profile/<profile-id>` to
   **`BedrockGeographicInferenceProfiles`**.
3. In **`BedrockFoundationModelsViaGeographicProfiles`**, add
   `arn:aws:bedrock:*::foundation-model/<base-model-id>` to `Resource` **and** add the same
   profile ARN to the `bedrock:InferenceProfileArn` condition list.
4. Enable the model under **Bedrock → Model access** in `<REGION>` (it may route to other
   Regions in the geography).

> If you deploy outside APAC, the catalog prefix changes (`us.*`, `eu.*`, `in.*`); rename
> the statement `Sid`s to taste — the structure is identical.

### Remove or replace a Legacy model

When Bedrock marks a model **Legacy**, the app surfaces an *"upgrade to an active model"*
error. To retire it cleanly:

1. Remove it from the catalog / `model_pricing.yaml` / `RAG_LLM_MODELS` (see
   [CONFIGURATION.md](CONFIGURATION.md)) and pick an active replacement.
2. Delete its ARN(s) from whichever statement granted it — and, for a profile model, drop
   its profile ARN from both the profiles statement and the condition list. Leaving stale
   grants behind breaks least privilege.

### Widen the size bands

Raising `RAG_LLM_SIZE_BANDS` or `CONV_RAG_AUX_SIZE_BANDS` (in [`../.env.defaults`](../.env.defaults))
exposes larger models already in the catalog — e.g. `apac.amazon.nova-pro-v1:0`,
`apac.anthropic.claude-haiku-4-5-*`, `apac.anthropic.claude-sonnet-4-5-*` (all `apac.*`
profiles → follow *Add a cross-Region model*), or the larger `qwen.*` ids (in-Region →
follow *Add an in-Region model*). Grant each newly-shown Bedrock model the same way.

## Beyond IAM: prerequisites & gotchas

- **IAM ≠ model access.** Each model must also be enabled under **Bedrock → Model access**
  in your Region and be available for on-demand `InvokeModel`. A missing grant shows as
  `ValidationException: Operation not allowed` — see the
  [Bedrock embeddings troubleshooting](AWS_DEPLOYMENT.md#bedrock-embeddings-validationexception-operation-not-allowed)
  note.
- **Region must match.** The in-Region and profile ARNs are pinned to `<REGION>`; set
  `AWS_REGION` (or `AWS_DEFAULT_REGION`) to the same value. The `apac.*` profiles are tuned
  for `ap-southeast-2` — changing Region means re-checking every id.
- **Keep both actions.** `bedrock:InvokeModel` authorises `InvokeModel` and the `Converse`
  API; `bedrock:InvokeModelWithResponseStream` authorises the streaming `InvokeModel` and
  `ConverseStream` paths the app uses on Steps 4–5. There is no separate `bedrock:Converse`
  action.
- **No control-plane permissions needed at runtime.** The catalog is static, so the app
  never calls `bedrock:ListFoundationModels` / `GetFoundationModelAvailability`. The `aws
  bedrock list-*` commands here are admin diagnostics you run with your own credentials.
- **Marketplace subscribe is separate.** Subscribing to a Marketplace-delivered model is a
  one-time admin action needing `aws-marketplace:Subscribe`; it is deliberately **not** in
  this runtime policy. Subscribe from the console, or attach those actions temporarily to
  an admin identity — not to the app's role.

## Verify

After applying the policy (and enabling model access), confirm a model is authorised:

```bash
aws bedrock get-foundation-model-availability \
  --region <REGION> --model-id amazon.titan-embed-text-v2:0
```

`authorizationStatus: AUTHORIZED` means the role can invoke it. Then exercise the app: run
a **Step 4** answer (chat model) and a **Semantic Search** over a Titan-embedded index
(embedding model) to cover both code paths end to end.

## References

- AWS — [Prerequisites for running model inference](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-prereq.html)
- AWS — [Using the Converse API](https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference-call.html)
- AWS — [Geographic cross-Region inference](https://docs.aws.amazon.com/bedrock/latest/userguide/geographic-cross-region-inference.html)
- This repo — [AWS_DEPLOYMENT.md](AWS_DEPLOYMENT.md) · [CONFIGURATION.md](CONFIGURATION.md) · [SECURITY.md](SECURITY.md)
