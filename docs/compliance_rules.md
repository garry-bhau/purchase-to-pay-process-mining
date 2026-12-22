# Compliance rules

**Status: agreed by the project author on 22 December 2026.**
The rules were agreed before they were run, but the rules and the results were added
to git in the same commit. The history therefore cannot prove the order.
Results are in `docs/compliance_results.md`.

A case that breaks a rule is a **flag for review**. It is not proof of fraud or
of a mistake. The four categories and what they require come from the 4TU
dataset description. The exact rules below are our own.

## How we count

1. **All cases are checked**, including unfinished ones. A step is only called
   missing if a later step that needs it has already happened. An open order
   without goods is not a problem. A cleared invoice without goods is.
2. **Percentages use only the cases a rule can test.** For example, a rule about
   clearing uses only cases with a cleared invoice.
3. **Steps in the same minute get the benefit of the doubt.** The log has no
   seconds, so we cannot know which came first.
4. **Cancelled steps are subtracted.** One receipt and one cancelled receipt
   means no receipt.
5. **A receipt** is a "Record Goods Receipt" or a "Record Service Entry Sheet".
6. **Two strengths of flag:**
   - **Strong:** the log clearly shows a step against the rule.
   - **Weak:** it looks unusual, but there is a common normal explanation.
   They are always reported separately and never added together.

## Matching rules

### All categories

| ID | Flag when | Strength | Possible normal explanation |
|---|---|---|---|
| M1 | The vendor's invoice date is before the day the order was created | Weak | The vendor date is wrong, or an order that covers past purchases |
| M2 | An invoice was cleared, but no active invoice was recorded before it | Strong | The invoice was recorded outside this log |
| M3 | The item was deleted and not reactivated, but an invoice was recorded or cleared after the deletion | Strong | A late invoice for goods delivered before the deletion |
| M4 | The price was changed after the first invoice was recorded | Weak | An agreed price correction |

### 3-way match, invoice after GR

The goods must arrive before the invoice is recorded.

| ID | Flag when | Strength | Possible normal explanation |
|---|---|---|---|
| A1 | An invoice was recorded when there was no active receipt | Strong | The receipt was entered late |
| A2 | An invoice was cleared when there was no active receipt | Strong | The receipt was entered late |
| A3 | At some point, more invoices than goods receipts had been recorded | Weak | One delivery billed in several invoices |

### 3-way match, invoice before GR

The invoice may come first, but must stay blocked until the goods arrive.

| ID | Flag when | Strength | Possible normal explanation |
|---|---|---|---|
| B1 | An invoice was cleared when there was no active receipt | Strong | The receipt was entered late, or it was a prepayment |
| B2 | The first invoice came before the first receipt and was cleared, but no "Remove Payment Block" appears before the clearing | Weak | The system removed the block without logging it |

### 2-way match

No goods receipt is needed, so only M1 to M4 apply, plus:

| ID | Flag when | Strength | Possible normal explanation |
|---|---|---|---|
| C1 | A receipt was recorded although none is expected | Weak | Extra information entered by staff |

### Consignment

Invoices are handled in a separate process.

| ID | Flag when | Strength | Possible normal explanation |
|---|---|---|---|
| D1 | An invoice was recorded or cleared | Strong | The wrong item category was chosen |

## Several receipts or invoices in one case

One order for yearly rent can have 12 receipts and 12 invoices. Comparing only
the first of each would miss problems in the later ones. So for A1, A2, A3, B1
and M2 we keep a **running count** and check it at every invoice or clearing:

| Step | Active receipts | Invoices | A1 (no receipt) | A3 (more invoices than receipts) |
|---|---:|---:|---|---|
| Goods receipt | 1 | 0 | | |
| Invoice | 1 | 1 | ok | ok |
| Invoice | 1 | 2 | ok | **flag** |
| Goods receipt | 2 | 2 | | |

A3 is weak because the log does not say which invoice belongs to which receipt.
A3 counts goods receipts only, not service entry sheets, because services often
have many entry sheets for one receipt. It is tested only for cases with at
least one goods receipt.

## Segregation of duties

Flag when the **same person** did both steps in the same case.

| ID | First step | Second step | Risk |
|---|---|---|---|
| S1 | Create Purchase Order Item | Record Goods Receipt | Could confirm goods that never arrived |
| S2 | Create Purchase Order Item | Record Invoice Receipt | Could order and bill without a second person |
| S3 | Record Goods Receipt | Record Invoice Receipt | Could confirm false goods to match an invoice |
| S4 | Record Invoice Receipt | Remove Payment Block | Could release their own invoice |
| S5 | Record Invoice Receipt | Clear Invoice | Could record and pay an invoice alone |

- **Only human users are compared.** Batch users are programs, and NONE means
  nobody was recorded.
- **A case is testable** if both steps have at least one human user.
- With several receipts or invoices, one matching pair is enough for a flag.
- We also show how many cases have both steps but cannot be tested.
- Small sites may allow one person to do both, with another control in place.
  The log does not show this.

## What we do not test, and why

| Not tested | Reason |
|---|---|
| Whether order, receipt and invoice **amounts** match | In most cases the value field only repeats the order value, so it does not show the real receipt or invoice amount |
| Who confirmed services | "Record Service Entry Sheet" never has a user |
| Who approved an order | It is unclear whether "Change Approval for Purchase Order" is an approval by a person or an automatic status change |
| More clearings than invoices | Clearing can be reversed and repeated in accounting, and the log does not show reversals |

## What we had already seen

To be open: Phases 1 to 4 had already shown some results before these rules
were written:

- M1 for orders from January to June 2018.
- C1 will be 0, because no 2-way item has a receipt.
- D1 will be 0, because no consignment item has a recorded or cleared invoice.
- One example case where the same person created the order and recorded the
  goods receipt (S1).

No other rule results were known.
