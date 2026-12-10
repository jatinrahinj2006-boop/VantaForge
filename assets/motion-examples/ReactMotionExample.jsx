import { motion, useReducedMotion } from "motion/react";

const items = ["Research", "Direction", "Build", "Audit"];

export function ReactMotionExample() {
  const reduceMotion = useReducedMotion();

  return (
    <section className="motionExample" aria-label="Workflow progress">
      {items.map((item, index) => (
        <motion.div
          className="motionStep"
          key={item}
          initial={reduceMotion ? false : { opacity: 0, y: 18 }}
          whileInView={reduceMotion ? undefined : { opacity: 1, y: 0 }}
          viewport={{ once: true, margin: "-80px" }}
          transition={{ duration: 0.42, delay: index * 0.06, ease: [0.22, 1, 0.36, 1] }}
        >
          <span>{String(index + 1).padStart(2, "0")}</span>
          <strong>{item}</strong>
        </motion.div>
      ))}
    </section>
  );
}
